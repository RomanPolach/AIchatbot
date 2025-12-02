# AI Document Assistant

A modern web application that combines document management with AI-powered analysis and database querying capabilities. Built with FastAPI backend and Streamlit frontend, featuring vector search for document retrieval and intelligent chat interfaces.

## Features

- **Document Management**: Upload, store, and manage PDF documents with automatic processing
- **AI-Powered Chat**: Natural language interface for document analysis and Q&A
- **Database Integration**: Direct database querying with AI assistance and schema exploration
- **Vector Search**: Semantic similarity search across document content
- **Multi-modal Support**: Handle both text and image content from documents
- **User Authentication**: Secure JWT-based authentication system
- **Type-Safe API**: Auto-generated OpenAPI client for robust API communication

## Architecture

### Backend (FastAPI)
- **FastAPI**: Modern, fast web framework for building APIs
- **Supabase**: PostgreSQL database with vector extensions for document storage
- **LangChain**: Framework for building AI applications with document retrieval
- **OpenAI & XAI**: Multiple AI model support for different capabilities
- **SQLParse**: SQL query validation and security
- **JWT Authentication**: Token-based security with bcrypt password hashing

### Frontend (Streamlit)
- **Streamlit**: Python web framework for rapid UI development
- **Auto-generated API Client**: Type-safe client from OpenAPI specification
- **Pydantic Models**: Data validation and serialization
- **Session State Management**: Persistent user sessions and authentication

### Document Processing
- **PyMuPDF**: PDF parsing and text extraction
- **PyPDF**: Alternative PDF processing library
- **Vector Embeddings**: Document chunking and semantic indexing
- **Image Extraction**: Handle visual content from PDFs

## Key Components

### API Layer
- **Authentication**: `/api/v1/login`, `/api/v1/register`
- **Documents**: Upload, retrieve, delete documents
- **Chat**: AI-powered document Q&A with session management
- **Database**: Schema exploration and query execution

### AI Agents
- **RAG Agent**: Main conversational agent with document retrieval
- **Database Subagent**: Specialized for SQL queries and database interaction
- **Tool Integration**: Structured tool calling for reliable operations

### Security Features
- **SQL Injection Prevention**: Query validation and whitelist
- **User Isolation**: Scoped database access per user
- **Input Validation**: Comprehensive request validation
- **Error Handling**: Graceful error responses and logging

## Technology Stack

```yaml
Backend:
  - FastAPI 0.121+
  - Python 3.12+
  - Supabase (PostgreSQL)
  - LangChain 1.0+
  - OpenAI API
  - XAI (Grok)
  
Frontend:
  - Streamlit 1.51+
  - Auto-generated OpenAPI client
  - Pydantic 2.12+
  - Type-safe API communication
  
Document Processing:
  - PyMuPDF 1.26+
  - PyPDF 6.1+
  - Vector embeddings
  - OCR capabilities
  
Security:
  - JWT tokens
  - bcrypt hashing
  - SQL parsing
  - Input validation
```

## Database Schema

The application uses a PostgreSQL database with the following main tables:

- **documents**: Document metadata and user ownership
- **document_pages**: Base64 encoded page images
- **document_chunks**: Vector embeddings for semantic search
- **users**: User authentication and profiles

## API Documentation

The API is fully documented with OpenAPI/Swagger specification available at:
- **Swagger UI**: `/docs`
- **ReDoc**: `/redoc`
- **OpenAPI JSON**: `/openapi.json`

## Development Setup

1. **Clone and Setup Environment**
   ```bash
   git clone <repository>
   cd testapi
   python -m venv .venv
   .venv\Scripts\activate
   ```

2. **Install Dependencies**
   ```bash
   uv pip install -r requirements.txt
   ```

3. **Environment Configuration**
   ```bash
   cp .env.example .env
   # Configure Supabase, OpenAI, XAI keys
   ```

4. **Database Setup**
   ```bash
   # Run migrations from migrations/ directory
   ```

5. **Start Development Server**
   ```bash
   uvicorn main:app --reload
   streamlit run chatbot_ui.py
   ```

## API Client Generation

The project uses auto-generated API clients for type-safe communication:

```bash
# Generate client from OpenAPI spec
openapi-generator-cli generate \
  -i https://your-api.com/openapi.json \
  -g python \
  -o generated_client \
  --skip-validate-spec
```

## Security Considerations

- **SQL Injection**: All database queries are validated and parameterized
- **Authentication**: JWT tokens with proper expiration and refresh
- **Authorization**: User-scoped database access prevents data leakage
- **Input Validation**: Comprehensive validation using Pydantic models
- **Rate Limiting**: API rate limiting to prevent abuse

## Deployment

The application is designed for cloud deployment with:
- **Docker Support**: Containerized deployment
- **Environment Variables**: Configuration via environment
- **Health Checks**: API health monitoring
- **Logging**: Structured logging for monitoring

