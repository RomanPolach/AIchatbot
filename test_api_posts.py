#!/usr/bin/env python3
"""
Test script to create posts via the API endpoints
This respects authentication and RLS policies
"""

import requests
import json

# Your deployed API URL
API_BASE_URL = "https://roman-e2d0frgzbdg5ecf7.westeurope-01.azurewebsites.net"

# Dummy posts data
dummy_posts = [
    {
        "title": "Welcome to Our API",
        "content": "This is the first post in our FastAPI application. It demonstrates how we can create and manage posts using Supabase as our backend database."
    },
    {
        "title": "Building Modern APIs with FastAPI", 
        "content": "FastAPI is an amazing framework for building APIs in Python. It provides automatic API documentation, type hints, and excellent performance. Combined with Supabase, we get a powerful full-stack solution."
    },
    {
        "title": "Docker Deployment Success",
        "content": "After battling with Azure App Service Python runtime issues, we successfully deployed our FastAPI application using Docker containers. This approach gives us complete control over the environment and eliminates dependency conflicts."
    },
    {
        "title": "Modern Python Development with UV",
        "content": "UV is revolutionizing Python dependency management. It's incredibly fast and solves dependency conflicts automatically. We used it to manage our project dependencies and generate a clean requirements.txt file."
    },
    {
        "title": "Azure Container Registry Tips", 
        "content": "When working with Azure Container Registry, remember to register the Microsoft.ContainerRegistry resource provider first. Also, use the --no-logs flag with 'az acr build' on Windows to avoid encoding issues."
    }
]

def test_root_endpoint():
    """Test the root endpoint"""
    print("Testing root endpoint...")
    try:
        response = requests.get(f"{API_BASE_URL}/")
        print(f"Status: {response.status_code}")
        print(f"Response: {response.json()}")
        return response.status_code == 200
    except Exception as e:
        print(f"Error: {e}")
        return False

def create_posts_via_api():
    """Create posts via API (requires authentication)"""
    print("\nTesting post creation...")
    print("Note: This requires authentication. You'll need to:")
    print("1. First register/login via your API")
    print("2. Get an authentication token")
    print("3. Use that token to create posts")
    
    # This is just a demonstration of what the API calls would look like
    for i, post in enumerate(dummy_posts, 1):
        print(f"\nPost {i}: {post['title']}")
        print("API call would be:")
        print(f"POST {API_BASE_URL}/api/v1/posts")
        print(f"Headers: Authorization: Bearer <your-token>")
        print(f"Data: {json.dumps(post, indent=2)}")

def test_docs():
    """Test the API documentation"""
    print("\nTesting API docs...")
    try:
        response = requests.get(f"{API_BASE_URL}/docs")
        print(f"Docs Status: {response.status_code}")
        if response.status_code == 200:
            print("API documentation is accessible!")
        return response.status_code == 200
    except Exception as e:
        print(f"Error: {e}")
        return False

if __name__ == "__main__":
    print("Testing FastAPI deployment...")
    print(f"API Base URL: {API_BASE_URL}")
    
    # Test basic connectivity
    if test_root_endpoint():
        print("✓ Root endpoint working!")
    else:
        print("✗ Root endpoint failed!")
        
    # Test docs
    if test_docs():
        print("✓ API docs working!")
    else:
        print("✗ API docs failed!")
    
    # Show how to create posts
    create_posts_via_api()
    
    print(f"\nTo actually create posts, visit: {API_BASE_URL}/docs")
    print("Use the interactive API documentation to:")
    print("1. Register a user or login")
    print("2. Get an authentication token") 
    print("3. Use the token to create posts via the POST /api/v1/posts endpoint")
