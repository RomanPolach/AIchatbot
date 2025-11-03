# Authentication Guide

Your API is now secured with JWT authentication! Here's how to use it.

## Setup

### 1. Install Dependencies
```bash
pip install -r requirements.txt
```

### 2. Create Users Table in Supabase

Go to your Supabase SQL Editor and run:

```sql
CREATE TABLE users (
    id SERIAL PRIMARY KEY,
    email VARCHAR(255) UNIQUE NOT NULL,
    hashed_password VARCHAR(255) NOT NULL,
    full_name VARCHAR(100),
    is_active BOOLEAN DEFAULT TRUE,
    created_at TIMESTAMP DEFAULT NOW(),
    updated_at TIMESTAMP DEFAULT NOW()
);

CREATE INDEX idx_users_email ON users(email);
```

### 3. Update .env File

Make sure your `.env` has:
```env
SUPABASE_URL=your_supabase_url
SUPABASE_KEY=your_supabase_key
SECRET_KEY=your-super-secret-jwt-key-change-this
```

**IMPORTANT:** Generate a secure SECRET_KEY for production:
```bash
python -c "import secrets; print(secrets.token_urlsafe(32))"
```

---

## API Endpoints

### Public Endpoints (No Authentication Required)

#### 1. Health Check
```bash
GET /
```

#### 2. Register New User
```bash
POST /register
Content-Type: application/json

{
  "email": "user@example.com",
  "password": "password123",
  "full_name": "John Doe"
}
```

**Response:**
```json
{
  "id": 1,
  "email": "user@example.com",
  "full_name": "John Doe",
  "is_active": true,
  "created_at": "2025-11-01T22:00:00"
}
```

#### 3. Login (Get Access Token)
```bash
POST /login
Content-Type: application/json

{
  "email": "user@example.com",
  "password": "password123"
}
```

**Response:**
```json
{
  "access_token": "eyJhbGciOiJIUzI1NiIsInR5cCI6IkpXVCJ9...",
  "token_type": "bearer"
}
```

---

### Protected Endpoints (Require Authentication)

All protected endpoints require the `Authorization` header:

```
Authorization: Bearer <your_access_token>
```

#### 1. Get Current User Info
```bash
GET /me
Authorization: Bearer eyJhbGciOiJIUzI1NiIsInR5cCI6IkpXVCJ9...
```

**Response:**
```json
{
  "id": 1,
  "email": "user@example.com",
  "full_name": "John Doe",
  "is_active": true,
  "created_at": "2025-11-01T22:00:00"
}
```

#### 2. Get All Posts
```bash
GET /posts
Authorization: Bearer eyJhbGciOiJIUzI1NiIsInR5cCI6IkpXVCJ9...
```

#### 3. Create Post
```bash
POST /posts?title=My Post&content=Post content here
Authorization: Bearer eyJhbGciOiJIUzI1NiIsInR5cCI6IkpXVCJ9...
```

---

## Testing with cURL

### 1. Register a User
```bash
curl -X POST "http://localhost:8000/register" \
  -H "Content-Type: application/json" \
  -d '{
    "email": "test@example.com",
    "password": "password123",
    "full_name": "Test User"
  }'
```

### 2. Login and Get Token
```bash
curl -X POST "http://localhost:8000/login" \
  -H "Content-Type: application/json" \
  -d '{
    "email": "test@example.com",
    "password": "password123"
  }'
```

**Save the token from response!**

### 3. Access Protected Endpoint
```bash
# Replace <TOKEN> with your actual token
curl -X GET "http://localhost:8000/me" \
  -H "Authorization: Bearer <TOKEN>"
```

### 4. Create a Post
```bash
curl -X POST "http://localhost:8000/posts?title=Hello&content=World" \
  -H "Authorization: Bearer <TOKEN>"
```

---

## Testing with Python

```python
import requests

BASE_URL = "http://localhost:8000"

# 1. Register
response = requests.post(f"{BASE_URL}/register", json={
    "email": "test@example.com",
    "password": "password123",
    "full_name": "Test User"
})
print(response.json())

# 2. Login
response = requests.post(f"{BASE_URL}/login", json={
    "email": "test@example.com",
    "password": "password123"
})
token = response.json()["access_token"]
print(f"Token: {token}")

# 3. Access protected endpoint
headers = {"Authorization": f"Bearer {token}"}
response = requests.get(f"{BASE_URL}/me", headers=headers)
print(response.json())

# 4. Create post
response = requests.post(
    f"{BASE_URL}/posts",
    params={"title": "My Post", "content": "Hello World"},
    headers=headers
)
print(response.json())
```

---

## Security Features

✅ **Password Hashing**: Passwords are hashed with bcrypt (never stored in plain text)
✅ **JWT Tokens**: Secure token-based authentication
✅ **Token Expiration**: Tokens expire after 24 hours
✅ **Email Validation**: Pydantic validates email format
✅ **Password Requirements**: Minimum 8 characters
✅ **Protected Endpoints**: Automatic 401 errors for invalid/missing tokens
✅ **User Status Check**: Inactive users cannot login

---

## Error Responses

### 401 Unauthorized (Invalid/Missing Token)
```json
{
  "detail": "Could not validate credentials"
}
```

### 400 Bad Request (Email Already Exists)
```json
{
  "detail": "Email already registered"
}
```

### 403 Forbidden (Inactive Account)
```json
{
  "detail": "Account is inactive"
}
```

---

## Next Steps

1. **Test the API** using the examples above
2. **Create a posts table** in Supabase if you want to test post creation
3. **Generate a secure SECRET_KEY** for production
4. **Deploy to Azure/Heroku** with proper environment variables

---

## File Structure

```
testapi/
├── main.py              # Main FastAPI app with endpoints
├── auth.py              # Password hashing & JWT token creation
├── dependencies.py      # Token validation & user authentication
├── requirements.txt     # Python dependencies
├── .env                 # Environment variables (gitignored)
└── AUTHENTICATION_GUIDE.md  # This file
```
