from langchain.tools import tool
from langchain_openai import OpenAIEmbeddings
from app.db.supabase import get_supabase
from app.db.user_scoped_supabase import UserScopedSupabase
from typing import List, Dict, Any
import os
from dotenv import load_dotenv

load_dotenv()

# Initialize embeddings
embeddings = OpenAIEmbeddings(openai_api_key=os.getenv("OPENAI_API_KEY"))

# Global scoped database instance (will be set per user)
_user_scoped_db = None

def set_user_scoped_db(user_scoped_db: UserScopedSupabase):
    """Set the user-scoped database for tools to use"""
    global _user_scoped_db
    _user_scoped_db = user_scoped_db

def get_user_scoped_db() -> UserScopedSupabase:
    """Get the current user-scoped database"""
    global _user_scoped_db
    if _user_scoped_db is None:
        raise RuntimeError("User-scoped database not initialized. Call set_user_scoped_db first.")
    return _user_scoped_db

@tool(response_format="content_and_artifact")
def vector_search_tool(query: str, numResults: int = 5) -> tuple[str, List[Dict[str, Any]]]:
    """
    Search user query is: {query}
    Search for relevant document chunks using vector similarity search.
    Returns text content with metadata including document_id, page_number, and chapter.
    
    Args:
        query: The search query string
        numResults: Number of results to return (default: 5, max: 20)
    """
    try:
        # Validate numResults parameter
        if numResults < 1:
            numResults = 1
        elif numResults > 20:
            numResults = 20
        
        # Get embedding for the query
        query_embedding = embeddings.embed_query(query)
        
        # Use user-scoped Supabase client for automatic user filtering
        user_scoped_db = get_user_scoped_db()
        
        # Call the match_documents function directly (user_id will be injected automatically)
        response = user_scoped_db.rpc("match_documents", {
            "query_embedding": query_embedding,
            "match_count": numResults
        }).execute()
        
        if not response.data:
            return "No relevant documents found for your query.", []
        
        # Filter results by similarity threshold (0.9 = 90% similarity minimum - very strict)
        similarity_threshold = 0.9
        filtered_results = []
        for doc in response.data:
            similarity = doc['similarity']  # No fallback - see actual data
            if similarity >= similarity_threshold:
                filtered_results.append(doc)
        
        # If no results meet threshold, return empty
        if not filtered_results:
            # Show what similarities we got for debugging
            similarities = [f"{doc['similarity']:.3f}" for doc in response.data]  # No fallback
            return f"No relevant documents found for your query (no results met {similarity_threshold} similarity threshold. Got similarities: {', '.join(similarities)})", []
        
        # Format the response with content and metadata
        content_parts = []
        artifacts = []
        
        for doc in filtered_results:
            # Get metadata safely
            metadata = doc.get('metadata', {}) or {}
            
            # Extract content
            content = doc.get('content', '')
            
            # Build content parts with metadata that LLM needs to call get_page_image_tool
            similarity = doc['similarity']  # No fallback
            content_parts.append(
                f"Source: {metadata.get('file_name', 'Unknown')} "
                f"(Document ID: {metadata.get('document_id', 'Unknown')}, "
                f"Page {metadata.get('page_number', 'Unknown')}, "
                f"Chunk {metadata.get('chunk_index', 'Unknown')} of {metadata.get('total_chunks', 'Unknown')}, "
                f"Similarity: {similarity:.3f}, "
                f"Chapter: {metadata.get('chapter', 'Unknown')})\n\n"
                f"Content: {content}"
            )
            
            # Artifacts only contain supplementary data for programmatic access
            artifact = {
                "chunk_index": metadata.get("chunk_index"),
                "total_chunks": metadata.get("total_chunks"),
                "char_count": metadata.get("char_count"),
                "chapter": metadata.get("chapter"),
                "user_id": metadata.get("user_id"),
                "similarity": similarity  # No fallback
            }
            
            # Only include non-None values
            artifacts.append({k: v for k, v in artifact.items() if v is not None})
        
        serialized_content = "\n\n---\n\n".join(content_parts)
        return serialized_content, artifacts
        
    except Exception as e:
        return f"Error searching documents: {str(e)}", []

@tool
def get_page_image_tool(document_id: str, page_number: int) -> str:
    """
    Retrieve a base64-encoded PNG image of a specific page from a document.
    The document_id should be a UUID string and page_number should be a positive integer.
    Returns a simple confirmation - the actual base64 image will be injected by middleware.
    """
    try:
        # This is a placeholder - the actual image retrieval happens in middleware
        return f"Retrieved page {page_number} from document {document_id}. Image will be processed for visual analysis."
        
    except Exception as e:
        return f"Error retrieving page image: {str(e)}"

@tool
def get_full_document_tool(document_id: str) -> str:
    """
    Retrieve the complete reconstructed document by assembling all chunks in order.
    Returns the full text content with metadata about the document structure.
    
    Args:
        document_id: The UUID of the document to retrieve
    """
    try:
        # Get user-scoped Supabase client for automatic user filtering
        user_scoped_db = get_user_scoped_db()
        
        # Get document info (explicitly filter by user_id)
        doc_response = user_scoped_db.table("documents") \
            .select("id, file_name, total_pages") \
            .eq("id", document_id) \
            .eq("user_id", user_scoped_db._user_id) \
            .execute()
        
        if not doc_response.data:
            return f"No document found with ID: {document_id}"
        
        document_info = doc_response.data[0]
        
        # Query all chunks for this document, ordered by metadata (explicitly filter by user_id)
        chunks_response = user_scoped_db.table("document_chunks") \
            .select("content, metadata") \
            .eq("metadata->>document_id", document_id) \
            .eq("user_id", user_scoped_db._user_id) \
            .order("metadata->>page_number") \
            .order("metadata->>chunk_index") \
            .execute()
        
        if not chunks_response.data:
            return f"No content found for document: {document_id}"
        
        # Group chunks by page and reconstruct
        pages = {}
        
        for chunk in chunks_response.data:
            metadata = chunk.get('metadata', {}) or {}
            page_num = metadata.get('page_number', 0)
            chunk_index = metadata.get('chunk_index', 0)
            content = chunk.get('content', '')
            chapter = metadata.get('chapter', 'N/A')
            
            # Group by page
            if page_num not in pages:
                pages[page_num] = []
            pages[page_num].append({
                'chunk_index': chunk_index,
                'content': content,
                'chapter': chapter
            })
        
        # Reconstruct document content
        content_parts = []
        content_parts.append(f"=== DOCUMENT: {document_info['file_name']} ===\n")
        content_parts.append(f"Document ID: {document_id}\n")
        content_parts.append(f"Total Pages: {document_info['total_pages']}\n")
        content_parts.append(f"Total Chunks: {len(chunks_response.data)}\n")
        content_parts.append("=" * 50 + "\n")
        
        # Assemble pages in order
        for page_num in sorted(pages.keys()):
            content_parts.append(f"\n--- PAGE {page_num} ---\n")
            
            # Sort chunks by index and assemble
            page_chunks = sorted(pages[page_num], key=lambda x: x['chunk_index'])
            current_chapter = None
            
            for chunk in page_chunks:
                chapter = chunk.get('chapter', 'N/A')
                if chapter != current_chapter and chapter != 'N/A':
                    content_parts.append(f"\nCHAPTER: {chapter}\n")
                    current_chapter = chapter
                
                content_parts.append(chunk['content'])
            
            content_parts.append("\n")
        
        full_content = "".join(content_parts)
        
        return full_content
        
    except Exception as e:
        return f"Error retrieving document: {str(e)}"

@tool
def list_documents_tool() -> str:
    """
    List all available documents in the database with their titles and IDs.
    Returns a formatted list of documents that can be used with get_full_document_tool.
    """
    try:
        # Get user-scoped Supabase client for automatic user filtering
        user_scoped_db = get_user_scoped_db()
        
        # Query all documents (explicitly filter by user_id)
        response = user_scoped_db.table("documents") \
            .select("id, file_name, storage_path, storage_url, total_pages, created_at") \
            .eq("user_id", user_scoped_db._user_id) \
            .order("created_at", desc=True) \
            .execute()
        
        if not response.data:
            return "No documents found in the database."
        
        documents = response.data
        
        # Format the response
        content_parts = []
        
        content_parts.append("=== AVAILABLE DOCUMENTS ===\n")
        content_parts.append(f"Total documents: {len(documents)}\n")
        content_parts.append("=" * 50 + "\n")
        
        for i, doc in enumerate(documents, 1):
            doc_id = doc.get('id', 'Unknown')
            file_name = doc.get('file_name', 'Unknown')
            total_pages = doc.get('total_pages', 'Unknown')
            created_at = doc.get('created_at', 'Unknown')
            
            content_parts.append(f"{i}. {file_name}")
            content_parts.append(f"   Document ID: {doc_id}")
            content_parts.append(f"   Total Pages: {total_pages}")
            content_parts.append(f"   Created: {created_at}")
            content_parts.append("")
        
        content_parts.append("\nUse these Document IDs with the get_full_document_tool to retrieve complete documents.")
        
        return "\n".join(content_parts)
        
    except Exception as e:
        return f"Error listing documents: {str(e)}"
