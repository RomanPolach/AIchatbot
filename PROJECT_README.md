# Document Chatbot - AI-Powered Document Analysis System

A full-stack application combining a **FastAPI backend** with a **Next.js chatbot UI** that enables users to upload PDF documents, ask questions about their content, and query connected databases using natural language.

---

## Screenshots

### Login Page
![Login Page](screen2.png)

### Chat Interface
![Chat Interface](screen1.png)

---

## Table of Contents

- [Overview](#overview)
- [Architecture](#architecture)
- [Technology Stack](#technology-stack)
- [AI Agent Structure](#ai-agent-structure)
- [API Endpoints](#api-endpoints)
- [Database Schema](#database-schema)
- [Getting Started](#getting-started)
- [Environment Variables](#environment-variables)

---

## Overview

This system provides:

- **PDF Document Upload & Processing** - Upload PDFs, extract text, generate page images, and store vector embeddings
- **AI-Powered Q&A** - Ask natural language questions about your documents
- **Multimodal Responses** - Get answers with relevant document page images
- **Database Querying** - Query connected databases using natural language via a specialized subagent
- **User Isolation** - Each user's documents and data are completely isolated
- **Session Memory** - Conversation context is maintained across messages

---

## Architecture

```
┌─────────────────────────────────────────────────────────────────────┐
│                         Next.js Frontend                            │
│                      (chatbot-nextjs/)                              │
│   - Login/Registration (Zustand + localStorage)                     │
│   - Document Upload/Management (React Query + Dropzone)             │
│   - Chat Interface (Framer Motion animations)                       │
└─────────────────────────────────────────────────────────────────────┘
                                │
                                ▼
┌─────────────────────────────────────────────────────────────────────┐
│                         FastAPI Backend                             │
│                          (main.py)                                  │
│   /api/v1/login     - JWT Authentication                            │
│   /api/v1/documents - Document CRUD operations                      │
│   /api/v1/chat      - AI Agent interaction                          │
│   /api/v1/database  - Database schema exploration                   │
└─────────────────────────────────────────────────────────────────────┘
                                │
                                ▼
┌─────────────────────────────────────────────────────────────────────┐
│                         AI Agent Layer                              │
│                    (app/agents/agent.py)                            │
│                                                                     │
│   ┌─────────────────────────────────────────────────────────────┐   │
│   │              Main RAG Agent (xAI Grok 4)                    │   │
│   │   - Vector search for document content                      │   │
│   │   - Page image retrieval                                    │   │
│   │   - Full document reconstruction                            │   │
│   │   - Delegates database queries to subagent                  │   │
│   └─────────────────────────────────────────────────────────────┘   │
│                          │                                          │
│                          ▼                                          │
│   ┌─────────────────────────────────────────────────────────────┐   │
│   │           Database Subagent (xAI Grok 4)                    │   │
│   │   - Schema introspection                                    │   │
│   │   - SQL query execution (SELECT only)                       │   │
│   └─────────────────────────────────────────────────────────────┘   │
└─────────────────────────────────────────────────────────────────────┘
                                │
                                ▼
┌─────────────────────────────────────────────────────────────────────┐
│                         Supabase                                    │
│   - PostgreSQL Database (documents, chunks, pages, users)           │
│   - Vector Store (pgvector for embeddings)                          │
│   - File Storage (PDF documents)                                    │
│   - Authentication                                                  │
└─────────────────────────────────────────────────────────────────────┘
```

---

## Technology Stack

### Backend
| Technology | Purpose |
|------------|---------|
| **FastAPI** | REST API framework |
| **Python 3.12** | Runtime environment |
| **Uvicorn** | ASGI server |
| **Pydantic** | Data validation and serialization |
| **python-jose** | JWT token handling |
| **bcrypt** | Password hashing |

### AI & LLM
| Technology | Purpose |
|------------|---------|
| **LangChain** | Agent orchestration framework |
| **LangGraph** | Stateful agent workflows with memory |
| **deepagents** | Hierarchical agent creation with subagents |
| **xAI Grok 4** | Primary LLM (grok-4-fast-non-reasoning) |
| **OpenAI Embeddings** | Text-to-vector conversion for semantic search |

### Database & Storage
| Technology | Purpose |
|------------|---------|
| **Supabase** | Backend-as-a-Service (PostgreSQL + Storage + Auth) |
| **pgvector** | Vector similarity search extension |
| **Supabase Storage** | PDF file storage |

### Document Processing
| Technology | Purpose |
|------------|---------|
| **PyMuPDF (fitz)** | PDF parsing, text extraction, image rendering |
| **LangChain Text Splitters** | Recursive text chunking |

### Frontend (Next.js)
| Technology | Purpose |
|------------|----------|
| **Next.js 14** | React framework with App Router |
| **React 18** | UI library |
| **TypeScript** | Type-safe JavaScript |
| **TailwindCSS** | Utility-first CSS styling |
| **Zustand** | Lightweight state management (auth, chat) |
| **React Query (@tanstack/react-query)** | Server state management & caching |
| **Framer Motion** | Animations and transitions |
| **Axios** | HTTP client for API calls |
| **react-dropzone** | Drag-and-drop file uploads |
| **react-markdown** | Markdown rendering in chat |
| **Lucide React** | Icon library |

### Deployment
| Technology | Purpose |
|------------|---------|
| **Docker** | Containerization |
| **Azure App Service** | Cloud hosting (optional) |

---

## AI Agent Structure

The system uses a **hierarchical multi-agent architecture** powered by LangChain and the `deepagents` library.

### Main RAG Agent

The primary agent handles document-related queries and orchestrates the overall conversation.

**Model:** `xAI Grok 4 Fast Non-Reasoning`

**Tools:**
1. **`vector_search_tool`** - Semantic search across document chunks using OpenAI embeddings
   - Returns text content with metadata (document ID, page number, chapter, similarity score)
   - Filters results by 90% similarity threshold
   
2. **`get_page_image_tool`** - Retrieves base64-encoded PNG images of document pages
   - Middleware intercepts and injects actual images for multimodal responses
   
3. **`get_full_document_tool`** - Reconstructs complete documents from chunks
   - Assembles all chunks in page/chunk order
   - Limited to 3 calls per thread via middleware
   
4. **`list_documents_tool`** - Lists all available documents with metadata

5. **`task()`** - Delegates queries to the database subagent

**Middleware:**
- **`ImageInjectionMiddleware`** - Intercepts `get_page_image_tool` calls and injects actual base64 images from the database
- **`ToolCallLimitMiddleware`** - Limits expensive tool calls (e.g., full document retrieval)

### Database Subagent

A specialized subagent for structured database queries.

**Model:** `xAI Grok 4 Fast Non-Reasoning`

**Tools:**
1. **`get_database_schema`** - Retrieves table schemas from Supabase OpenAPI endpoint
2. **`execute_query_tool`** - Executes validated SELECT queries
   - SQL validation using `sqlparse`
   - Only SELECT statements allowed for safety

### Memory & State

- **`InMemorySaver`** - LangGraph checkpointer for conversation persistence
- **Session-based threading** - Each session maintains its own conversation history
- **User-scoped data** - `UserScopedSupabase` wrapper ensures data isolation

### System Prompts

Located in `app/agents/system_prompts.py`:

- **`MAIN_RAG_AGENT_PROMPT`** - Instructs the main agent on tool usage, citation requirements, and when to delegate to subagents
- **`DATABASE_SUBAGENT_PROMPT`** - Guides the database subagent on query execution and result formatting

---

## API Endpoints

### Authentication
| Method | Endpoint | Description |
|--------|----------|-------------|
| POST | `/api/v1/login` | Authenticate user, returns JWT token |

### Documents
| Method | Endpoint | Description |
|--------|----------|-------------|
| POST | `/api/v1/documents/upload` | Upload single PDF |
| POST | `/api/v1/documents/upload-multiple` | Upload multiple PDFs |
| GET | `/api/v1/documents` | List user's documents |
| GET | `/api/v1/documents/{id}/full` | Get reconstructed document |
| GET | `/api/v1/documents/{id}/page/{num}` | Get page image |
| DELETE | `/api/v1/documents/{id}` | Delete document |

### Chat
| Method | Endpoint | Description |
|--------|----------|-------------|
| POST | `/api/v1/chat` | Send message to AI agent |

### Database
| Method | Endpoint | Description |
|--------|----------|-------------|
| GET | `/api/v1/database/tables` | Get accessible database tables |

---

## Database Schema

### `documents`
Stores document metadata.
```
- id (UUID, PK)
- file_name (text)
- storage_path (text)
- storage_url (text)
- total_pages (integer)
- user_id (UUID, FK)
- created_at (timestamp)
```

### `document_pages`
Stores rendered page images.
```
- id (UUID, PK)
- document_id (UUID, FK)
- page_number (integer)
- base64_image (text)
- user_id (UUID, FK)
```

### `document_chunks`
Stores text chunks with vector embeddings.
```
- id (UUID, PK)
- content (text)
- metadata (JSONB) - includes document_id, page_number, chunk_index, chapter
- embedding (vector)
- user_id (UUID, FK)
```

### Vector Search Function
`match_documents(query_embedding, user_id, match_count)` - RPC function for similarity search with user filtering.

---

## Getting Started

### Prerequisites
- Python 3.12+
- Supabase project with pgvector extension
- API keys for xAI and OpenAI

### Installation

1. **Clone and install dependencies:**
```bash
pip install -r requirements.txt
```

2. **Configure environment variables** (see below)

3. **Run the API server:**
```bash
uvicorn main:app --reload --host 0.0.0.0 --port 8000
```

4. **Run the Next.js frontend:**
```bash
cd chatbot-nextjs
npm install
npm run dev
```
Frontend runs on `http://localhost:3000`

### Docker Deployment
```bash
docker build -t document-chatbot .
docker run -p 8000:8000 --env-file .env document-chatbot
```

---

## Environment Variables

Create a `.env` file with:

```env
# Supabase
SUPABASE_URL=https://your-project.supabase.co
SUPABASE_KEY=your-anon-key
SUPABASE_SERVICE_KEY=your-service-key

# AI Models
XAI_API_KEY=your-xai-api-key
OPENAI_API_KEY=your-openai-api-key

# JWT
JWT_SECRET_KEY=your-secret-key
JWT_ALGORITHM=HS256

# Next.js Frontend (.env.local in chatbot-nextjs/)
NEXT_PUBLIC_API_BASE_URL=http://localhost:8000
```

---

## Key Design Decisions

1. **User Data Isolation** - `UserScopedSupabase` wrapper automatically injects `user_id` filters into all queries
2. **Multimodal Support** - Middleware pattern allows injecting images into tool responses for visual LLM analysis
3. **Hierarchical Agents** - Main agent delegates specialized tasks (database queries) to subagents
4. **Strict RAG** - Agent is instructed to ONLY answer from retrieved documents, never from general knowledge
5. **Session Memory** - LangGraph checkpointer maintains conversation context across messages
6. **Safety Guards** - Database subagent only allows SELECT queries, validated via SQL parsing
