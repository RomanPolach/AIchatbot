# Documents API

## Overview

The Documents API allows you to upload PDF files, which are automatically processed and stored in three ways:

1. **Original PDF** - Stored in Supabase Storage
2. **Page Images** - Each page rendered as base64-encoded PNG (150 DPI for readability)
3. **Text Chunks** - Document chunked and stored with metadata (ready for vector embeddings)

## Setup

### 1. Run Database Migration

Execute the SQL in `migrations/create_documents_tables.sql` in your Supabase SQL Editor.

### 2. Create Storage Bucket

In Supabase Dashboard:
- Go to Storage
- Create a new bucket named `documents`
- Set it to **public** (or configure RLS policies)

### 3. Install Dependencies

```bash
pip install -r requirements.txt
```

Required packages:
```
PyMuPDF>=1.23.0
langchain-text-splitters>=0.0.1
langchain-community>=0.0.1
langchain-openai>=0.0.1
openai>=1.0.0
```

### 4. Set OpenAI API Key

Add to your `.env` file:
```
OPENAI_API_KEY=your-openai-api-key
```

This is required for generating embeddings using OpenAI's `text-embedding-ada-002` model.

## API Endpoints

### Upload Document

**POST** `/api/v1/documents/upload`

Upload a PDF file and process it automatically.

**Request:**
- Content-Type: `multipart/form-data`
- Body: `file` (PDF file)
- Headers: `Authorization: Bearer <token>`

**Response:**
```json
{
  "id": "uuid",
  "file_name": "contract.pdf",
  "storage_path": "documents/uuid/contract.pdf",
  "storage_url": "https://[project].supabase.co/storage/v1/object/public/documents/...",
  "total_pages": 10,
  "total_chunks": 25,
  "created_at": "2025-11-04T18:00:00"
}
```

### Get All Documents

**GET** `/api/v1/documents`

Get all documents uploaded by the current user.

**Headers:** `Authorization: Bearer <token>`

**Response:**
```json
[
  {
    "id": "uuid",
    "file_name": "contract.pdf",
    "storage_url": "https://...",
    "total_pages": 10,
    "created_at": "2025-11-04T18:00:00"
  }
]
```

### Get Document Page Image

**GET** `/api/v1/documents/{document_id}/page/{page_number}`

Get base64-encoded PNG image of a specific page.

**Headers:** `Authorization: Bearer <token>`

**Response:**
```json
{
  "page_number": 1,
  "base64_image": "iVBORw0KGgoAAAANSUhEUgAA..."
}
```

**Usage with LLM:**
```python
import requests

response = requests.get(
    f"http://localhost:8000/api/v1/documents/{doc_id}/page/1",
    headers={"Authorization": f"Bearer {token}"}
)

page_data = response.json()

# Send to OpenAI GPT-4 Vision
openai.ChatCompletion.create(
    model="gpt-4-vision-preview",
    messages=[
        {
            "role": "user",
            "content": [
                {"type": "text", "text": "What's in this document?"},
                {
                    "type": "image_url",
                    "image_url": {
                        "url": f"data:image/png;base64,{page_data['base64_image']}"
                    }
                }
            ]
        }
    ]
)
```

### Delete Document

**DELETE** `/api/v1/documents/{document_id}`

Delete a document and all related data (cascades to chunks and page images).

**Headers:** `Authorization: Bearer <token>`

**Response:**
```json
{
  "message": "Document deleted successfully"
}
```

## Document Processing Details

### Page Image Quality

- **DPI:** 150 (optimal balance between readability and file size)
- **Format:** PNG
- **Encoding:** Base64
- **Typical size:** 100-500KB per page (encoded)

### Text Chunking & Vector Embeddings

- **Chunk size:** 1000 characters
- **Overlap:** 100 characters
- **Separators:** Paragraphs, newlines, spaces
- **Embeddings:** OpenAI `text-embedding-ada-002` (1536 dimensions)
- **Vector Store:** LangChain SupabaseVectorStore

**Automatic embedding generation:** When you upload a document, embeddings are automatically generated and stored using LangChain's SupabaseVectorStore integration.

### Chapter Detection

Automatically detects chapter headings based on:
- **Bold + numbered** (e.g., "1. Introduction")
- **Larger font** (entire line in bigger font)
- **Short CAPS + numbered** (e.g., "5. PRICING")

Each chunk includes chapter metadata:
- First chunk: `"chapter": "5. Pricing"`
- Subsequent chunks: `"chapter": "5. Pricing - CONTINUED"`

### Metadata Structure

```json
{
  "document_id": "uuid",
  "file_name": "contract.pdf",
  "chunk_index": 1,
  "total_chunks": 25,
  "char_count": 987,
  "chapter": "5. Pricing",
  "user_id": "user-uuid"
}
```

## Database Schema

### `documents` Table
- `id` - UUID (primary key)
- `file_name` - Original filename
- `storage_path` - Path in Supabase Storage
- `storage_url` - Public URL to PDF
- `total_pages` - Number of pages
- `user_id` - Owner UUID
- `created_at` - Timestamp

### `document_pages` Table
- `id` - UUID (primary key)
- `document_id` - Foreign key to documents (CASCADE DELETE)
- `page_number` - Page number (1-indexed)
- `base64_image` - Base64-encoded PNG
- `created_at` - Timestamp

### `document_chunks` Table (LangChain Compatible)
- `id` - UUID (primary key)
- `content` - Chunk text (corresponds to Document.pageContent)
- `metadata` - JSONB with document_id, chapter, file info, user_id
- `embedding` - Vector(1536) for OpenAI embeddings

**Note:** This table follows LangChain's SupabaseVectorStore schema and includes the `match_documents` function for similarity search.

## Security

- **Authentication:** All endpoints require valid JWT token
- **Access Control:** Handled at API level (user_id in metadata)
- **Cascade Delete:** Deleting a document removes all chunks and page images
- **No RLS:** Using custom JWT auth instead of Supabase auth

## Vector Search & RAG

### Similarity Search

Use LangChain's SupabaseVectorStore for semantic search:

```python
from langchain_community.vectorstores import SupabaseVectorStore
from langchain_openai import OpenAIEmbeddings

embeddings = OpenAIEmbeddings()
vector_store = SupabaseVectorStore(
    embedding=embeddings,
    client=supabase,
    table_name="document_chunks",
    query_name="match_documents"
)

# Search with user filter
results = vector_store.similarity_search(
    "What are the pricing terms?",
    k=5,
    filter={"user_id": user_id}
)
```

### RAG Implementation

1. **User query** → Generate embedding
2. **Vector search** → Find top K relevant chunks
3. **Fetch page images** → Get base64 images for relevant pages
4. **Send to LLM** → Combine text chunks + images as context

```python
# Get relevant chunks
chunks = vector_store.similarity_search(query, k=3, filter={"user_id": user_id})

# Get page image for most relevant chunk
doc_id = chunks[0].metadata["document_id"]
page_response = supabase.table("document_pages")\
    .select("base64_image")\
    .eq("document_id", doc_id)\
    .eq("page_number", 1)\
    .single()

# Send to GPT-4 Vision
openai.ChatCompletion.create(
    model="gpt-4-vision-preview",
    messages=[{
        "role": "user",
        "content": [
            {"type": "text", "text": f"Context: {chunks[0].page_content}\n\nQuestion: {query}"},
            {"type": "image_url", "image_url": {"url": f"data:image/png;base64,{page_response.data['base64_image']}"}}
        ]
    }]
)
```
