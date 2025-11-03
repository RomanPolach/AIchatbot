#!/usr/bin/env python3
"""
Script to create dummy posts in Supabase database
Run this locally: python create_dummy_posts.py
"""

import os
from supabase import create_client
from dotenv import load_dotenv
import uuid
from datetime import datetime

# Load environment variables
load_dotenv()

SUPABASE_URL = os.getenv("SUPABASE_URL")
SUPABASE_KEY = os.getenv("SUPABASE_KEY")

if not SUPABASE_URL or not SUPABASE_KEY:
    print("Error: SUPABASE_URL and SUPABASE_KEY must be set in .env file")
    exit(1)

# Create Supabase client
supabase = create_client(SUPABASE_URL, SUPABASE_KEY)

# Dummy posts data - all using user_id "2"
dummy_posts = [
    {
        "id": str(uuid.uuid4()),
        "title": "Welcome to Our API",
        "content": "This is the first post in our FastAPI application. It demonstrates how we can create and manage posts using Supabase as our backend database.",
        "user_id": "2",
        "created_at": datetime.now().isoformat()
    },
    {
        "id": str(uuid.uuid4()),
        "title": "Building Modern APIs with FastAPI",
        "content": "FastAPI is an amazing framework for building APIs in Python. It provides automatic API documentation, type hints, and excellent performance. Combined with Supabase, we get a powerful full-stack solution.",
        "user_id": "2",
        "created_at": datetime.now().isoformat()
    },
    {
        "id": str(uuid.uuid4()),
        "title": "Docker Deployment Success",
        "content": "After battling with Azure App Service Python runtime issues, we successfully deployed our FastAPI application using Docker containers. This approach gives us complete control over the environment and eliminates dependency conflicts.",
        "user_id": "2",
        "created_at": datetime.now().isoformat()
    },
    {
        "id": str(uuid.uuid4()),
        "title": "Modern Python Development with UV",
        "content": "UV is revolutionizing Python dependency management. It's incredibly fast and solves dependency conflicts automatically. We used it to manage our project dependencies and generate a clean requirements.txt file.",
        "user_id": "2",
        "created_at": datetime.now().isoformat()
    },
    {
        "id": str(uuid.uuid4()),
        "title": "Azure Container Registry Tips",
        "content": "When working with Azure Container Registry, remember to register the Microsoft.ContainerRegistry resource provider first. Also, use the --no-logs flag with 'az acr build' on Windows to avoid encoding issues.",
        "user_id": "2",
        "created_at": datetime.now().isoformat()
    }
]

def create_dummy_users():
    """Create dummy users first"""
    dummy_users = [
        {"id": "dummy-user-1", "email": "alice@example.com", "name": "Alice Johnson"},
        {"id": "dummy-user-2", "email": "bob@example.com", "name": "Bob Smith"},
        {"id": "dummy-user-3", "email": "charlie@example.com", "name": "Charlie Brown"}
    ]
    
    print("Creating dummy users...")
    try:
        # Check if users table exists and create users
        for user in dummy_users:
            response = supabase.table("users").upsert(user).execute()
            print(f"Created user: {user['name']}")
    except Exception as e:
        print(f"Users table might not exist or users already created: {e}")

def create_posts():
    """Create dummy posts"""
    print("Creating dummy posts...")
    
    try:
        # Insert all posts at once
        response = supabase.table("posts").insert(dummy_posts).execute()
        
        if response.data:
            print(f"Successfully created {len(response.data)} dummy posts!")
            for post in response.data:
                print(f"   - {post['title']}")
        else:
            print("Failed to create posts")
            
    except Exception as e:
        print(f"Error creating posts: {e}")
        print("Make sure your 'posts' table exists in Supabase with columns: id, title, content, user_id, created_at")

if __name__ == "__main__":
    print("Creating dummy posts for FastAPI blog...")
    print(f"Connecting to Supabase: {SUPABASE_URL}")
    
    # Create posts only
    create_posts()
    
    print("Done! Check your Supabase dashboard to see the new posts.")
