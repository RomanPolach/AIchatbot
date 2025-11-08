#!/usr/bin/env python3
"""
Fix Database Issues
"""

import os
from dotenv import load_dotenv
from supabase import Client, create_client

load_dotenv()

def fix_database():
    """Fix the database issues"""
    
    supabase_url = os.getenv("SUPABASE_URL")
    supabase_key = os.getenv("SUPABASE_KEY")
    
    if not supabase_url or not supabase_key:
        print("❌ SUPABASE_URL or SUPABASE_KEY not found")
        return
    
    print("🔧 Connecting to Supabase...")
    supabase = create_client(supabase_url, supabase_key)
    
    print("\n🔧 Fixing document_pages missing user_id...")
    
    # Update document_pages to match documents user_id
    try:
        result = supabase.rpc("fix_document_pages_user_id").execute()
        print(f"✅ Fixed document_pages: {result.data}")
    except Exception as e:
        print(f"⚠️ RPC function not found, using manual update...")
        
        # Manual fix
        update_sql = """
        UPDATE document_pages 
        SET user_id = documents.user_id 
        FROM documents 
        WHERE document_pages.document_id = documents.id 
        AND document_pages.user_id != documents.user_id
        """
        
        # This would need to be run manually in Supabase SQL editor
        print("Run this in Supabase SQL editor:")
        print(update_sql)
    
    print("\n🔧 Checking for function conflicts...")
    
    # Test both function versions
    try:
        # Test old version (without user_id)
        response = supabase.rpc("match_documents", {
            "query_embedding": [0.1] * 1536,
            "match_count": 1
        }).execute()
        print("✅ Old function version works")
    except Exception as e:
        print(f"❌ Old function failed: {e}")
    
    try:
        # Test new version (with user_id)
        response = supabase.rpc("match_documents", {
            "query_embedding": [0.1] * 1536,
            "match_count": 1,
            "user_id": 2
        }).execute()
        print("✅ New function version works")
    except Exception as e:
        print(f"❌ New function failed: {e}")
    
    print("\n🔧 Summary:")
    print("1. Run the SQL fix in Supabase SQL editor")
    print("2. Drop one of the match_documents functions to resolve conflict")
    print("3. Test document upload again")

if __name__ == "__main__":
    fix_database()
