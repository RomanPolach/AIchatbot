import sys
import os
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))

from dotenv import load_dotenv
from fastapi import FastAPI, HTTPException, Request
from fastapi.responses import JSONResponse
import traceback
from app.api.v1.router import api_router

load_dotenv()

app = FastAPI(
    title="Secure API with Authentication",
    description="Production-ready FastAPI with proper architecture",
    version="1.0.0"
)

# Centralized exception handler
@app.exception_handler(Exception)
async def global_exception_handler(request: Request, exc: Exception):
    """Catch all unhandled exceptions and return detailed error"""
    if isinstance(exc, HTTPException):
        raise exc
    
    error_detail = str(exc)
    error_traceback = traceback.format_exc()
    
    print(f"ERROR on {request.method} {request.url}")
    print(f"Error: {error_detail}")
    print(f"Traceback:\n{error_traceback}")
    
    return JSONResponse(
        status_code=500,
        content={
            "detail": f"Internal server error: {error_detail}",
            "path": str(request.url),
            "method": request.method
        }
    )

@app.get("/")
async def root():
    """Health check endpoint"""
    return {"message": "Dummy API is running!"}

# Include API v1 router
app.include_router(api_router, prefix="/api/v1")
