# RAG Agent with xAI Grok Implementation

## Overview

This implementation adds a sophisticated RAG (Retrieval-Augmented Generation) agent to the FastAPI application, powered by xAI's Grok model with multimodal capabilities.

## Architecture

```
User Query → POST /api/v1/chat → LangChain Agent (xAI Grok 4 Fast) → Tools:
                                                              ├─ vector_search_tool
                                                              └─ get_page_image_tool
                                                                    ↓
                                                        ImageInjectionMiddleware
                                                        (injects base64 images)
                                                                    ↓
                                                              Agent Response
```

## Components

### 1. Agent Tools (`app/agents/tools.py`)

**vector_search_tool:**
- Searches `document_chunks` using SupabaseVectorStore
- Returns: Text chunks with metadata (document_id, page_number, chapter)
- No user filtering (public documents)
- Uses `response_format="content_and_artifact"` for better data handling

**get_page_image_tool:**
- Input: `document_id`, `page_number`
- Returns: Simple text confirmation
- Middleware injects actual base64 image for multimodal processing

### 2. ImageInjectionMiddleware (`app/agents/middleware.py`)

- Intercepts `get_page_image_tool` results
- Fetches base64 image from `document_pages` table
- Modifies ToolMessage to include multimodal content:
```python
content=[
    {"type": "text", "text": "Retrieved page..."},
    {"type": "image", "source_type": "base64", "data": "..."}
]
```

### 3. Agent Setup (`app/agents/agent.py`)

- Uses `init_chat_model("grok-4-fast", model_provider="xai")`
- Configured with tools and middleware
- System prompt guides agent behavior for document Q&A

### 4. Chat Endpoint (`app/api/v1/endpoints/chat.py`)

**POST** `/api/v1/chat`
- Request: `{query: str, session_id?: str}`
- Response: `{answer: str, sources: [...], session_id: str}`
- Requires JWT authentication
- Handles multimodal responses from the agent

## Setup Instructions

### 1. Install Dependencies

```bash
pip install -r requirements.txt
```

### 2. Environment Variables

Add to your `.env` file:
```
XAI_API_KEY=your-xai-api-key-here
OPENAI_API_KEY=your-openai-api-key-here  # For embeddings
SUPABASE_URL=your-supabase-url
SUPABASE_KEY=your-supabase-key
```

### 3. Database Setup

Ensure you have the required tables:
- `documents` - Document metadata
- `document_pages` - Base64 page images
- `document_chunks` - Text chunks with embeddings (LangChain compatible)

### 4. Run the Application

```bash
uvicorn app.main:app --reload
```

## Usage Examples

### Basic Chat Request

```bash
curl -X POST "http://localhost:8000/api/v1/chat" \
  -H "Authorization: Bearer YOUR_JWT_TOKEN" \
  -H "Content-Type: application/json" \
  -d '{
    "query": "What are the pricing terms mentioned in the documents?"
  }'
```

### Response Format

```json
{
  "answer": "Based on the documents, the pricing terms include...",
  "sources": [
    {
      "document_id": "uuid",
      "page_number": 5,
      "chapter": "5. Pricing",
      "file_name": "contract.pdf",
      "content": "The pricing structure is as follows..."
    }
  ],
  "session_id": "session_user123_hash"
}
```

## Key Features

✅ **Agent-driven search** - Grok decides when to search and when to get images  
✅ **Vision-capable** - Multimodal support via xAI Grok  
✅ **Public documents** - No user filtering for broader access  
✅ **Clean architecture** - Middleware handles image injection seamlessly  
✅ **Source citations** - Automatic source tracking and referencing  
✅ **Session management** - Optional session IDs for conversation context  

## Testing

Run the test script to verify implementation:

```bash
python test_rag_agent.py
```

This will test:
- Agent creation and initialization
- Tool functionality
- Middleware behavior
- Basic chat functionality

## Deployment Notes

### Azure Deployment

1. Update dependencies in `pyproject.toml`
2. Add `XAI_API_KEY` to Azure configuration
3. Deploy via ACR using existing deployment scripts

### Production Considerations

- Secure your API keys in production
- Monitor agent usage and costs
- Implement rate limiting for the chat endpoint
- Consider caching for frequently accessed documents
- Add logging for debugging and analytics

## Troubleshooting

### Common Issues

1. **"xAI API key not found"** - Ensure `XAI_API_KEY` is set in `.env`
2. **"Vector search returns no results"** - Check that documents are properly indexed with embeddings
3. **"Image retrieval fails"** - Verify `document_pages` table has base64 image data
4. **"Agent not responding"** - Check model availability and API credentials

### Debug Mode

Enable debug logging by setting:
```python
import logging
logging.basicConfig(level=logging.DEBUG)
```

## Future Enhancements

- User-specific document filtering
- Conversation memory/context
- More sophisticated image analysis
- Document upload integration
- Streaming responses
- Tool usage analytics
