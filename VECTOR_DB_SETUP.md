# Vector Database Setup Summary

## ✅ What We Built

A complete document processing pipeline with **LangChain SupabaseVectorStore** integration:

1. **Upload PDFs** → Stored in Supabase Storage
2. **Extract page images** → Base64-encoded PNGs (150 DPI)
3. **Chunk text** → RecursiveCharacterTextSplitter (1000 chars, 100 overlap)
4. **Generate embeddings** → OpenAI text-embedding-ada-002
5. **Store in vector DB** → LangChain SupabaseVectorStore with pgvector

## 🔧 Key Changes Made

### 1. Database Schema (LangChain Compatible)

**Updated `document_chunks` table:**
```sql
CREATE TABLE document_chunks (
  id uuid PRIMARY KEY,
  content text NOT NULL,           -- LangChain Document.pageContent
  metadata jsonb,                   -- LangChain Document.metadata
  embedding vector(1536)            -- OpenAI embeddings
);
```

**Added `match_documents` function:**
```sql
CREATE FUNCTION match_documents (
  query_embedding vector(1536),
  filter jsonb DEFAULT '{}'
) RETURNS TABLE (
  id uuid,
  content text,
  metadata jsonb,
  similarity float
)
```

This function enables LangChain's similarity search with metadata filtering.

### 2. Endpoint Implementation

**File:** `app/api/v1/endpoints/documents.py`

**Key features:**
- Uses `SupabaseVectorStore.from_documents()` to automatically:
  - Generate embeddings via OpenAI
  - Store chunks with embeddings in `document_chunks` table
- Includes chapter detection in metadata
- Stores user_id for access control

**Code snippet:**
```python
from langchain_community.vectorstores import SupabaseVectorStore
from langchain_openai import OpenAIEmbeddings
from langchain.schema import Document

# Create LangChain documents
langchain_docs = [
    Document(page_content=chunk, metadata={
        "document_id": doc_id,
        "file_name": filename,
        "chapter": chapter_name,
        "user_id": user_id
    })
]

# Automatically embed and store
embeddings = OpenAIEmbeddings()
vector_store = SupabaseVectorStore.from_documents(
    langchain_docs,
    embeddings,
    client=supabase,
    table_name="document_chunks",
    query_name="match_documents"
)
```

### 3. Dependencies Added

**File:** `requirements.txt`

```
PyMuPDF>=1.23.0                  # PDF parsing & rendering
langchain-text-splitters>=0.0.1  # Text chunking
langchain-community>=0.0.1       # SupabaseVectorStore
langchain-openai>=0.0.1          # OpenAI embeddings
openai>=1.0.0                    # OpenAI API
```

## 🚀 How to Use

### Setup

1. **Run migration:**
   ```sql
   -- Execute migrations/create_documents_tables.sql in Supabase SQL Editor
   ```

2. **Create storage bucket:**
   - Supabase Dashboard → Storage → Create bucket `documents`

3. **Install dependencies:**
   ```bash
   pip install -r requirements.txt
   ```

4. **Set environment variables:**
   ```bash
   OPENAI_API_KEY=your-openai-key
   SUPABASE_URL=your-supabase-url
   SUPABASE_KEY=your-supabase-key
   ```

### Upload Documents

**Single upload:**
```bash
curl -X POST "http://localhost:8000/api/v1/documents/upload" \
  -H "Authorization: Bearer <token>" \
  -F "file=@contract.pdf"
```

**Multiple upload:**
```bash
curl -X POST "http://localhost:8000/api/v1/documents/upload-multiple" \
  -H "Authorization: Bearer <token>" \
  -F "files=@doc1.pdf" \
  -F "files=@doc2.pdf"
```

### Vector Search (RAG)

```python
from langchain_community.vectorstores import SupabaseVectorStore
from langchain_openai import OpenAIEmbeddings

# Initialize vector store
embeddings = OpenAIEmbeddings()
vector_store = SupabaseVectorStore(
    embedding=embeddings,
    client=supabase,
    table_name="document_chunks",
    query_name="match_documents"
)

# Search with user filter
results = vector_store.similarity_search(
    "What are the payment terms?",
    k=5,
    filter={"user_id": current_user_id}
)

# Results contain:
# - results[0].page_content (chunk text)
# - results[0].metadata (document_id, chapter, etc.)
```

## 📊 Data Flow

```
PDF Upload
    ↓
1. Store in Supabase Storage
    ↓
2. Extract pages → Base64 PNG images → document_pages table
    ↓
3. Extract text → Chunk with RecursiveCharacterTextSplitter
    ↓
4. Detect chapters → Add to metadata
    ↓
5. Create LangChain Documents
    ↓
6. SupabaseVectorStore.from_documents()
    ├─→ Generate embeddings (OpenAI API)
    └─→ Insert into document_chunks table
    ↓
7. Store document metadata → documents table
```

## 🔍 Metadata Structure

Each chunk in the vector DB contains:

```json
{
  "document_id": "uuid-of-pdf",
  "file_name": "contract.pdf",
  "chunk_index": 1,
  "total_chunks": 25,
  "char_count": 987,
  "chapter": "5. Pricing",
  "user_id": "user-uuid"
}
```

**Benefits:**
- Filter by `user_id` for multi-tenant access control
- Filter by `document_id` to search within specific documents
- Filter by `chapter` to search specific sections
- Track chunk position for context reconstruction

## 🎯 Next Steps: RAG Endpoint

Create a search/query endpoint:

```python
@router.post("/documents/search")
async def search_documents(
    query: str,
    k: int = 5,
    current_user: dict = Depends(get_current_user),
    supabase: Client = Depends(get_supabase)
):
    embeddings = OpenAIEmbeddings()
    vector_store = SupabaseVectorStore(
        embedding=embeddings,
        client=supabase,
        table_name="document_chunks",
        query_name="match_documents"
    )
    
    results = vector_store.similarity_search(
        query,
        k=k,
        filter={"user_id": str(current_user["id"])}
    )
    
    return {
        "query": query,
        "results": [
            {
                "content": doc.page_content,
                "metadata": doc.metadata,
                "document_id": doc.metadata["document_id"]
            }
            for doc in results
        ]
    }
```

## 🔐 Security Notes

- **No RLS:** Using custom JWT authentication instead of Supabase auth
- **Access control:** Filter by `user_id` in metadata during vector search
- **API-level security:** All endpoints require valid JWT token
- **Cascade delete:** Deleting document removes all chunks and pages

## 📝 Important Files

- `migrations/create_documents_tables.sql` - Database schema
- `app/api/v1/endpoints/documents.py` - Upload endpoints
- `app/schemas/document.py` - Pydantic models
- `DOCUMENTS_API.md` - Full API documentation
- `requirements.txt` - Dependencies
