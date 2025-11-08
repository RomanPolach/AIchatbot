#!/usr/bin/env python3
"""
Test User Isolation
Check if users can see other users' data
"""

import os
from dotenv import load_dotenv
from supabase import Client, create_client

load_dotenv()

def test_user_isolation():
    """Test if user isolation is working"""
    
    supabase_url = os.getenv("SUPABASE_URL")
    supabase_key = os.getenv("SUPABASE_KEY")
    
    if not supabase_url or not supabase_key:
        print("❌ SUPABASE_URL or SUPABASE_KEY not found")
        return
    
    print("🔍 Testing User Isolation...")
    supabase = create_client(supabase_url, supabase_key)
    
    # Test 1: Check documents table directly
    print("\n📋 Test 1: Direct documents table query")
    print("-" * 50)
    
    try:
        response = supabase.table("documents").select("id, file_name, user_id").execute()
        if response.data:
            print("ALL documents in database:")
            for doc in response.data:
                print(f"  - ID: {doc['id']}, User: {doc['user_id']}, File: {doc['file_name']}")
        else:
            print("No documents found")
    except Exception as e:
        print(f"Error: {e}")
    
    # Test 2: Test match_documents function without user_id
    print("\n📋 Test 2: match_documents WITHOUT user_id")
    print("-" * 50)
    
    try:
        response = supabase.rpc("match_documents", {
            "query_embedding": [0.1] * 1536,
            "match_count": 10
        }).execute()
        
        if response.data:
            print("Results WITHOUT user_id filter:")
            for result in response.data:
                metadata = result.get('metadata', {})
                user_id = metadata.get('user_id', 'N/A')
                print(f"  - User: {user_id}, Content: {result['content'][:50]}...")
        else:
            print("No results")
    except Exception as e:
        print(f"Error: {e}")
    
    # Test 3: Test match_documents function WITH user_id
    print("\n📋 Test 3: match_documents WITH user_id=2")
    print("-" * 50)
    
    try:
        response = supabase.rpc("match_documents", {
            "query_embedding": [0.1] * 1536,
            "match_count": 10,
            "user_id": 2
        }).execute()
        
        if response.data:
            print("Results WITH user_id=2 filter:")
            for result in response.data:
                metadata = result.get('metadata', {})
                user_id = metadata.get('user_id', 'N/A')
                print(f"  - User: {user_id}, Content: {result['content'][:50]}...")
        else:
            print("No results for user_id=2")
    except Exception as e:
        print(f"Error: {e}")
    
    # Test 4: Test match_documents function WITH user_id=4
    print("\n📋 Test 4: match_documents WITH user_id=4")
    print("-" * 50)
    
    try:
        response = supabase.rpc("match_documents", {
            "query_embedding": [0.1] * 1536,
            "match_count": 10,
            "user_id": 4
        }).execute()
        
        if response.data:
            print("Results WITH user_id=4 filter:")
            for result in response.data:
                metadata = result.get('metadata', {})
                user_id = metadata.get('user_id', 'N/A')
                print(f"  - User: {user_id}, Content: {result['content'][:50]}...")
        else:
            print("No results for user_id=4")
    except Exception as e:
        print(f"Error: {e}")
    
    print("\n" + "="*60)
    print("SECURITY CHECK COMPLETE")
    print("If Test 2 shows results from multiple users,")
    print("then the match_documents function is NOT filtering properly!")
    print("="*60)

if __name__ == "__main__":
    test_user_isolation()
