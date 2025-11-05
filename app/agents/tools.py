from langchain.tools import tool
from langchain_openai import OpenAIEmbeddings
from app.db.supabase import get_supabase
from typing import List, Dict, Any
import os
from dotenv import load_dotenv

load_dotenv()

# Initialize embeddings
embeddings = OpenAIEmbeddings(openai_api_key=os.getenv("OPENAI_API_KEY"))

@tool(response_format="content_and_artifact")
def vector_search_tool(query: str) -> tuple[str, List[Dict[str, Any]]]:
    """
    Search user query is: {query}
    Search for relevant document chunks using vector similarity search.
    Returns text content with metadata including document_id, page_number, and chapter.
    """
    try:
        # Get embedding for the query
        query_embedding = embeddings.embed_query(query)
        
        # Use Supabase client directly to avoid langchain-community bug
        supabase = get_supabase()
        
        # Call the match_documents function directly
        response = supabase.rpc("match_documents", {
            "query_embedding": query_embedding,
            "match_count": 5
        }).execute()
        
        if not response.data:
            return "No relevant documents found for your query.", []
        
        # Format the response with content and metadata
        content_parts = []
        artifacts = []
        
        for doc in response.data:
            # Get metadata safely
            metadata = doc.get('metadata', {}) or {}
            
            # Extract content
            content = doc.get('content', '')
            
            # Build content parts with metadata that LLM needs to call get_page_image_tool
            content_parts.append(
                f"Source: {metadata.get('file_name', 'Unknown')} "
                f"(Document ID: {metadata.get('document_id', 'Unknown')}, "
                f"Page {metadata.get('page_number', '?')}, "
                f"Chunk {metadata.get('chunk_index', '?')} of {metadata.get('total_chunks', '?')}, "
                f"Chapter: {metadata.get('chapter', 'N/A')})\n"
                f"Content: {content}"
            )
            
            # Artifacts only contain supplementary data for programmatic access
            artifact = {
                "chunk_index": metadata.get("chunk_index"),
                "total_chunks": metadata.get("total_chunks"),
                "char_count": metadata.get("char_count"),
                "chapter": metadata.get("chapter"),
                "user_id": metadata.get("user_id"),
                "similarity": doc.get('similarity', 0.0)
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
