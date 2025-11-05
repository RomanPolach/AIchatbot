# Vector Search & Page Number Fix

## Problem
The document chunking logic was missing page numbers in metadata, making it impossible for the RAG agent to use the `get_page_image_tool` because it didn't know which page each chunk came from.

## Solution

### 1. Fixed Document Upload (`documents.py`)
**Added page number tracking during chunking:**
- Extract text page-by-page instead of all at once
- Track page boundaries (start_pos, end_pos, page_num)
- Map each chunk's character position to its page number
- Add `page_number` to chunk metadata

### 2. Updated Vector Search Tool (`tools.py`)
**Added page_number to search results:**
- Include `page_number` in artifacts returned to agent
- Display page number in formatted output
- Agent can now call `get_page_image_tool(document_id, page_number)`

## Metadata Structure
Each chunk now includes:
```json
{
  "document_id": "uuid",
  "file_name": "example.pdf",
  "page_number": 5,           // NEW! Critical for image retrieval
  "chunk_index": 10,
  "total_chunks": 50,
  "char_count": 987,
  "chapter": "Chapter 2",
  "user_id": "123"
}
```

## How It Works
1. **Upload**: Document is processed, text extracted page-by-page with boundaries tracked
2. **Chunking**: Each chunk is mapped to its source page number
3. **Vector Search**: Agent searches and gets chunks with page numbers
4. **Image Retrieval**: Agent can now call `get_page_image_tool(document_id, page_number)`

## Next Steps
- Redeploy the application
- Re-upload existing documents (old chunks don't have page numbers)
- Test RAG agent with image retrieval
