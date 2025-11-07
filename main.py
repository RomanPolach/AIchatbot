import sys
import os
import logging
import time
import httpx

from dotenv import load_dotenv
from fastapi import FastAPI, HTTPException, Request
from fastapi.responses import JSONResponse, HTMLResponse, Response
import fastapi
import traceback

from app.api.v1.router import api_router

load_dotenv()

# Configure logging
logging.basicConfig(level=logging.INFO)
logger = logging.getLogger(__name__)

app = FastAPI(
    title="Secure API with Authentication",
    description="Production-ready FastAPI with proper architecture",
    version="1.0.0"
)

# Request logging middleware
@app.middleware("http")
async def log_requests(request: Request, call_next):
    start_time = time.time()
    
    # Log incoming request details
    logger.info(f"🔥 REQUEST: {request.method} {request.url}")
    logger.info(f"📍 Client: {request.client.host if request.client else 'unknown'}")
    
    # Log headers
    headers = dict(request.headers)
    logger.info(f"📋 Headers: {headers}")
    
    # Log body for POST/PUT requests
    if request.method in ["POST", "PUT", "PATCH"]:
        try:
            body = await request.body()
            if body:
                # Try to parse as JSON for better readability
                import json
                try:
                    body_json = json.loads(body.decode())
                    logger.info(f"📦 Body: {json.dumps(body_json, indent=2)}")
                except:
                    logger.info(f"📦 Body: {body.decode()}")
        except Exception as e:
            logger.info(f"📦 Body: [Error reading body: {str(e)}]")
    
    response = await call_next(request)
    
    # Log response
    process_time = time.time() - start_time
    logger.info(f"✅ RESPONSE: {response.status_code} - Time: {process_time:.3f}s")
    logger.info("=" * 80)
    
    return response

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
