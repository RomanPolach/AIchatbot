#!/usr/bin/env python3
"""
Test if UserScopedSupabase is working
"""

import os
from dotenv import load_dotenv
from supabase import Client, create_client
from app.db.user_scoped_supabase import UserScopedSupabase

load_dotenv()

def test_scoped_db():
    """Test if UserScopedSupabase properly filters"""
    
    supabase_url = os.getenv("SUPABASE_URL")
    supabase_key = os.getenv("SUPABASE_KEY")
    
    if not supabase_url or not supabase_key:
        print("❌ SUPABASE_URL or SUPABASE_KEY not found")
        return
    
    print("🔍 Testing UserScopedSupabase...")
    
    # Create raw Supabase client
    raw_supabase = create_client(supabase_url, supabase_key)
    
    # Create scoped client for user 2
    scoped_db_user2 = UserScopedSupabase(raw_supabase, "2")
    
    # Create scoped client for user 4  
    scoped_db_user4 = UserScopedSupabase(raw_supabase, "4")
    
    # Test 1: Raw query (should show all)
    print("\n📋 Test 1: Raw Supabase query")
    print("-" * 50)
    response = raw_supabase.table("documents").select("id, file_name, user_id").execute()
    print(f"Raw query found {len(response.data)} documents")
    for doc in response.data:
        print(f"  - User {doc['user_id']}: {doc['file_name']}")
    
    # Test 2: Scoped query for user 2
    print("\n📋 Test 2: UserScopedSupabase for user 2")
    print("-" * 50)
    response = scoped_db_user2.table("documents").select("id, file_name, user_id").execute()
    print(f"Scoped query for user 2 found {len(response.data)} documents")
    for doc in response.data:
        print(f"  - User {doc['user_id']}: {doc['file_name']}")
    
    # Test 3: Scoped query for user 4
    print("\n📋 Test 3: UserScopedSupabase for user 4")
    print("-" * 50)
    response = scoped_db_user4.table("documents").select("id, file_name, user_id").execute()
    print(f"Scoped query for user 4 found {len(response.data)} documents")
    for doc in response.data:
        print(f"  - User {doc['user_id']}: {doc['file_name']}")
    
    # Test 4: RPC function with scoped client
    print("\n📋 Test 4: RPC match_documents with scoped client (user 2)")
    print("-" * 50)
    response = scoped_db_user2.rpc("match_documents", {
        "query_embedding": [0.1] * 1536,
        "match_count": 5
    }).execute()
    
    print(f"RPC for user 2 found {len(response.data)} results")
    for result in response.data:
        metadata = result.get('metadata', {})
        user_id = metadata.get('user_id', 'N/A')
        print(f"  - User {user_id}: {result['content'][:50]}...")
    
    print("\n" + "="*60)
    print("SCOPED DB TEST COMPLETE")
    print("If scoped queries show only one user's data, it's working.")
    print("If they show multiple users, there's a bug.")
    print("="*60)

if __name__ == "__main__":
    test_scoped_db()
