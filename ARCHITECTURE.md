# Project Architecture

## Structure

```
testapi/
├── app/
│   ├── main.py                 # FastAPI app, exception handlers
│   ├── dependencies.py         # get_current_user dependency
│   │
│   ├── api/
│   │   └── v1/
│   │       ├── router.py       # Combines all endpoint routers
│   │       └── endpoints/
│   │           ├── auth.py     # /register, /login
│   │           ├── users.py    # /me
│   │           └── posts.py    # /posts
│   │
│   ├── schemas/
│   │   ├── user.py             # UserRegister, UserLogin, UserResponse
│   │   ├── token.py            # Token
│   │   └── post.py             # Post
│   │
│   ├── services/
│   │   └── auth_service.py     # Business logic for auth
│   │
│   ├── core/
│   │   └── security.py         # hash_password, verify_password, create_token
│   │
│   └── db/
│       └── supabase.py         # Database client
│
├── requirements.txt
├── .env
└── startup.txt
```

## Layers

### 1. **API Layer** (`app/api/v1/endpoints/`)
- HTTP request/response handling
- Route definitions
- Input validation (via Pydantic)
- Calls service layer

### 2. **Service Layer** (`app/services/`)
- Business logic
- Orchestrates operations
- Calls database
- Independent of HTTP (testable)

### 3. **Core Layer** (`app/core/`)
- Security functions
- Utilities
- Configuration

### 4. **Database Layer** (`app/db/`)
- Database client
- Connection management

### 5. **Schemas** (`app/schemas/`)
- Pydantic models
- Request/response validation
- Data transfer objects (DTOs)

## API Endpoints

**Base URL:** `https://roman-e2d0frgzbdg5ecf7.westeurope-01.azurewebsites.net`

### Public Endpoints
- `GET /` - Health check
- `POST /api/v1/register` - Register new user
- `POST /api/v1/login` - Login and get token

### Protected Endpoints (Require Bearer Token)
- `GET /api/v1/me` - Get current user
- `GET /api/v1/posts` - Get all posts
- `POST /api/v1/posts` - Create new post

## Benefits of This Structure

✅ **Separation of Concerns** - Each layer has one responsibility
✅ **Testability** - Business logic can be tested without HTTP
✅ **Maintainability** - Easy to find and modify code
✅ **Scalability** - Easy to add new features
✅ **Reusability** - Services can be used by multiple endpoints
✅ **Professional** - Follows industry best practices

## How to Run Locally

```bash
# Install dependencies
pip install -r requirements.txt

# Run with uvicorn
uvicorn app.main:app --reload

# Or with gunicorn (production)
gunicorn -w 2 -k uvicorn.workers.UvicornWorker app.main:app --bind 0.0.0.0:8000
```

## How to Deploy

```bash
# Zip the app
Compress-Archive -Path app,*.txt,*.md -DestinationPath deploy.zip -Force

# Deploy to Azure
az webapp deploy --name roman --resource-group AZure-ai --src-path deploy.zip --type zip --async true
```
