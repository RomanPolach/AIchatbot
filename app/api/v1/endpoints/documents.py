from fastapi import APIRouter, Depends, HTTPException, UploadFile, File
from supabase import Client
from typing import List
from pydantic import BaseModel
import fitz
import base64
import uuid
from datetime import datetime
import re
from langchain_text_splitters import RecursiveCharacterTextSplitter
from langchain_community.vectorstores import SupabaseVectorStore
from langchain_openai import OpenAIEmbeddings
from langchain_core.documents import Document

from app.schemas.document import DocumentUploadResponse, DocumentMetadata, DocumentPage
from app.dependencies import get_current_user
from app.db.supabase import get_supabase

router = APIRouter()


class DocumentListResponse(BaseModel):
    documents: List[dict]


@router.get("/list", response_model=DocumentListResponse)
async def list_documents(
    current_user: dict = Depends(get_current_user)
):
    """
    List all documents with their metadata.
    Returns document IDs, filenames, and other metadata.
    """
    try:
        supabase = get_supabase()
        
        # Query documents for current user only
        response = supabase.table("documents") \
            .select("id, file_name, storage_path, storage_url, total_pages, created_at") \
            .eq("user_id", current_user["id"]) \
            .order("created_at", desc=True) \
            .execute()
        
        if not response.data:
            return {"documents": []}
        
        return {"documents": response.data}
        
    except Exception as e:
        raise HTTPException(status_code=500, detail=f"Error listing documents: {str(e)}")

@router.get("/{document_id}/full")
async def get_full_document(
    document_id: str,
    current_user: dict = Depends(get_current_user)
):
    """
    Get complete reconstructed document by assembling all chunks in order.
    Returns the full text content with metadata.
    """
    try:
        supabase = get_supabase()
        
        # Get document info (filter by current user)
        doc_response = supabase.table("documents") \
            .select("id, file_name, total_pages") \
            .eq("id", document_id) \
            .eq("user_id", current_user["id"]) \
            .execute()
        
        if not doc_response.data:
            raise HTTPException(status_code=404, detail="Document not found")
        
        document_info = doc_response.data[0]
        
        # Query all chunks for this document, ordered by metadata (filter by user)
        chunks_response = supabase.table("document_chunks") \
            .select("content, metadata") \
            .eq("metadata->>document_id", document_id) \
            .eq("user_id", current_user["id"]) \
            .order("metadata->>page_number") \
            .order("metadata->>chunk_index") \
            .execute()
        
        if not chunks_response.data:
            return {
                "document_id": document_id,
                "file_name": document_info["file_name"],
                "total_pages": document_info["total_pages"],
                "total_chunks": 0,
                "content": "No content found for this document."
            }
        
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
        
        return {
            "document_id": document_id,
            "file_name": document_info["file_name"],
            "total_pages": document_info["total_pages"],
            "total_chunks": len(chunks_response.data),
            "content": full_content
        }
        
    except HTTPException:
        raise
    except Exception as e:
        raise HTTPException(status_code=500, detail=f"Error retrieving full document: {str(e)}")


def sanitize_filename(filename: str) -> str:
    """Sanitize filename to be safe for storage (ASCII only, no spaces)"""
    name, ext = filename.rsplit('.', 1) if '.' in filename else (filename, '')
    name = re.sub(r'[^a-zA-Z0-9\-]', '_', name)
    name = re.sub(r'_+', '_', name)
    name = name.strip('_')
    return f"{name}.{ext}" if ext else name


def detect_headings(pdf_bytes: bytes):
    """Detect chapter headings based on font size and bold formatting."""
    doc = fitz.open(stream=pdf_bytes, filetype="pdf")
    headings = []
    char_position = 0
    font_sizes = []
    
    for page in doc:
        blocks = page.get_text("dict")["blocks"]
        for block in blocks:
            if block["type"] == 0:
                for line in block["lines"]:
                    line_text = ""
                    line_font_size = 0
                    is_bold = False
                    
                    for span in line["spans"]:
                        line_text += span["text"]
                        line_font_size = max(line_font_size, span["size"])
                        if span["flags"] & 2**4:
                            is_bold = True
                        font_sizes.append(span["size"])
                    
                    line_text = line_text.strip()
                    if line_text:
                        avg_font_size = sum(font_sizes) / len(font_sizes) if font_sizes else 12
                        
                        is_numbered = line_text[0].isdigit() and '. ' in line_text[:10]
                        is_short_caps = line_text.isupper() and len(line_text) < 80
                        line_has_only_large_font = all(span["size"] > avg_font_size + 1 for span in line["spans"])
                        
                        is_heading = (
                            (is_bold and is_numbered) or
                            line_has_only_large_font or
                            (is_short_caps and is_numbered)
                        )
                        
                        if is_heading:
                            headings.append((char_position, line_text))
                        
                        char_position += len(line_text) + 1
    
    doc.close()
    return headings


def get_chapter_for_position(position: int, headings: list):
    """Get the chapter heading for a given character position."""
    current_chapter = None
    current_chapter_pos = None
    
    for heading_pos, heading_text in headings:
        if heading_pos <= position:
            current_chapter = heading_text
            current_chapter_pos = heading_pos
        else:
            break
    
    if current_chapter:
        first_occurrence_pos = next((pos for pos, text in headings if text == current_chapter), None)
        is_continued = current_chapter_pos != first_occurrence_pos or position > current_chapter_pos + len(current_chapter) + 100
        return current_chapter, is_continued
    
    return None, False


async def _process_single_document(
    file: UploadFile,
    current_user: dict,
    supabase: Client
) -> DocumentUploadResponse:
    """Internal function to process a single PDF document"""
    if not file.filename.lower().endswith('.pdf'):
        raise HTTPException(status_code=400, detail=f"Only PDF files are allowed: {file.filename}")
    
    pdf_bytes = await file.read()
    document_id = str(uuid.uuid4())
    
    sanitized_filename = sanitize_filename(file.filename)
    storage_path = f"documents/{document_id}/{sanitized_filename}"
    
    try:
        supabase.storage.from_("documents").upload(
            storage_path,
            pdf_bytes,
            {"content-type": "application/pdf"}
        )
    except Exception as e:
        raise HTTPException(status_code=500, detail=f"Failed to upload PDF: {str(e)}")
    
    storage_url = supabase.storage.from_("documents").get_public_url(storage_path)
    
    doc = fitz.open(stream=pdf_bytes, filetype="pdf")
    num_pages = len(doc)
    
    document_record = {
        "id": document_id,
        "file_name": file.filename,
        "storage_path": storage_path,
        "storage_url": storage_url,
        "total_pages": num_pages,
        "user_id": current_user["id"]
    }
    
    supabase.table("documents").insert(document_record).execute()
    
    for page_num in range(num_pages):
        page = doc[page_num]
        pix = page.get_pixmap(dpi=150)
        img_bytes = pix.tobytes("png")
        base64_image = base64.b64encode(img_bytes).decode('utf-8')
        
        page_data = {
            "document_id": document_id,
            "page_number": page_num + 1,
            "base64_image": base64_image,
            "user_id": current_user["id"]
        }
        
        supabase.table("document_pages").insert(page_data).execute()
    
    headings = detect_headings(pdf_bytes)
    
    # Extract text page-by-page and track page boundaries
    full_text = ""
    page_boundaries = []  # List of (start_pos, end_pos, page_num)
    
    for page_num, page in enumerate(doc, start=1):
        page_text = page.get_text() + "\n"
        start_pos = len(full_text)
        full_text += page_text
        end_pos = len(full_text)
        page_boundaries.append((start_pos, end_pos, page_num))
    
    doc.close()
    
    def get_page_number(char_pos: int) -> int:
        """Get page number for a given character position"""
        for start, end, page_num in page_boundaries:
            if start <= char_pos < end:
                return page_num
        return page_boundaries[-1][2] if page_boundaries else 1  # Default to last page
    
    text_splitter = RecursiveCharacterTextSplitter(
        chunk_size=1000,
        chunk_overlap=100,
        length_function=len,
        separators=["\n\n", "\n", " ", ""]
    )
    
    chunks = text_splitter.split_text(full_text)
    
    langchain_docs = []
    current_pos = 0
    
    for idx, chunk in enumerate(chunks, start=1):
        chunk_start_pos = full_text.find(chunk, current_pos)
        if chunk_start_pos == -1:
            chunk_start_pos = current_pos
        
        chunk_end_pos = chunk_start_pos + len(chunk)
        
        # Get the page number where this chunk starts
        page_number = get_page_number(chunk_start_pos)
        
        chapter = None
        is_continued = True
        
        for heading_pos, heading_text in headings:
            if chunk_start_pos <= heading_pos < chunk_end_pos:
                chapter = heading_text
                is_continued = False
                break
        
        if not chapter:
            chapter, is_continued = get_chapter_for_position(chunk_start_pos, headings)
        
        metadata = {
            "document_id": document_id,
            "file_name": file.filename,
            "page_number": page_number,  # ADD PAGE NUMBER!
            "chunk_index": idx,
            "total_chunks": len(chunks),
            "char_count": len(chunk),
            "user_id": str(current_user["id"])
        }
        
        if chapter:
            if is_continued:
                metadata["chapter"] = f"{chapter} - CONTINUED"
            else:
                metadata["chapter"] = chapter
        
        langchain_docs.append(Document(page_content=chunk, metadata=metadata))
        current_pos = chunk_start_pos + len(chunk)
    
    embeddings = OpenAIEmbeddings()
    vector_store = SupabaseVectorStore.from_documents(
        langchain_docs,
        embeddings,
        client=supabase,
        table_name="document_chunks",
        query_name="match_documents",
        chunk_size=500
    )
    
    return DocumentUploadResponse(
        id=document_id,
        file_name=file.filename,
        storage_path=storage_path,
        storage_url=storage_url,
        total_pages=num_pages,
        total_chunks=len(chunks),
        created_at=datetime.now()
    )


@router.post("/documents/upload", response_model=DocumentUploadResponse)
async def upload_document(
    file: UploadFile = File(...),
    current_user: dict = Depends(get_current_user),
    supabase: Client = Depends(get_supabase)
):
    """
    Upload a single PDF document and process it:
    1. Store original PDF in Supabase Storage
    2. Extract and store base64 images of each page
    3. Chunk text and store in vector database
    """
    return await _process_single_document(file, current_user, supabase)


@router.post("/documents/upload-multiple", response_model=List[DocumentUploadResponse])
async def upload_multiple_documents(
    files: List[UploadFile] = File(...),
    current_user: dict = Depends(get_current_user),
    supabase: Client = Depends(get_supabase)
):
    """
    Upload multiple PDF documents and process them:
    1. Store original PDFs in Supabase Storage
    2. Extract and store base64 images of each page
    3. Chunk text and store in vector database
    
    Returns list of upload results for each file.
    """
    results = []
    errors = []
    
    for file in files:
        try:
            result = await _process_single_document(file, current_user, supabase)
            results.append(result)
        except Exception as e:
            errors.append({
                "file_name": file.filename,
                "error": str(e)
            })
    
    if errors and not results:
        raise HTTPException(
            status_code=400,
            detail=f"All uploads failed: {errors}"
        )
    
    if errors:
        print(f"Warning: Some files failed to upload: {errors}")
    
    return results


@router.get("/documents", response_model=List[DocumentMetadata])
async def get_documents(
    current_user: dict = Depends(get_current_user),
    supabase: Client = Depends(get_supabase)
):
    """Get all documents for the current user"""
    response = supabase.table("documents")\
        .select("id, file_name, storage_url, total_pages, created_at")\
        .eq("user_id", current_user["id"])\
        .execute()
    
    return response.data


@router.get("/documents/{document_id}/page/{page_number}", response_model=DocumentPage)
async def get_document_page(
    document_id: str,
    page_number: int,
    current_user: dict = Depends(get_current_user),
    supabase: Client = Depends(get_supabase)
):
    """Get base64 image of a specific page"""
    doc_response = supabase.table("documents")\
        .select("user_id")\
        .eq("id", document_id)\
        .single()\
        .execute()
    
    if not doc_response.data:
        raise HTTPException(status_code=404, detail="Document not found")
    
    if doc_response.data["user_id"] != current_user["id"]:
        raise HTTPException(status_code=403, detail="Access denied")
    
    page_response = supabase.table("document_pages")\
        .select("page_number, base64_image")\
        .eq("document_id", document_id)\
        .eq("page_number", page_number)\
        .single()\
        .execute()
    
    if not page_response.data:
        raise HTTPException(status_code=404, detail="Page not found")
    
    return page_response.data


@router.delete("/documents/{document_id}")
async def delete_document(
    document_id: str,
    current_user: dict = Depends(get_current_user),
    supabase: Client = Depends(get_supabase)
):
    """Delete a document and all related data (cascades to chunks and pages)"""
    doc_response = supabase.table("documents")\
        .select("user_id, storage_path")\
        .eq("id", document_id)\
        .single()\
        .execute()
    
    if not doc_response.data:
        raise HTTPException(status_code=404, detail="Document not found")
    
    if doc_response.data["user_id"] != current_user["id"]:
        raise HTTPException(status_code=403, detail="Access denied")
    
    try:
        supabase.storage.from_("documents").remove([doc_response.data["storage_path"]])
    except Exception as e:
        print(f"Warning: Failed to delete file from storage: {e}")
    
    supabase.table("documents").delete().eq("id", document_id).execute()
    
    return {"message": "Document deleted successfully"}
