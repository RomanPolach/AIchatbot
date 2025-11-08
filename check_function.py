#!/usr/bin/env python3
"""
Check what match_documents function actually exists
"""

import os
from dotenv import load_dotenv
from supabase import Client, create_client

load_dotenv()

def check_function():
    """Check the actual function signature"""
    
    supabase_url = os.getenv("SUPABASE_URL")
    supabase_key = os.getenv("SUPABASE_KEY")
    supabase = create_client(supabase_url, supabase_key)
    
    print("🔍 Checking match_documents function...")
    
    # Try different parameter combinations to see what works
    test_cases = [
        {"desc": "Old signature (query, match_count)", "params": {"query_embedding": [0.1]*1536, "match_count": 1}},
        {"desc": "With user_id (query, user_id, match_count)", "params": {"query_embedding": [0.1]*1536, "user_id": 2, "match_count": 1}},
        {"desc": "Positional (query, user_id, match_count)", "args": ([0.1]*1536, 2, 1)},
    ]
    
    for test in test_cases:
        print(f"\n📋 Testing: {test['desc']}")
        try:
            if "args" in test:
                response = supabase.rpc("match_documents", *test["args"]).execute()
            else:
                response = supabase.rpc("match_documents", test["params"]).execute()
            print(f"✅ SUCCESS: {len(response.data) if response.data else 0} results")
            if response.data and len(response.data) > 0:
                result = response.data[0]
                print(f"   Keys: {list(result.keys())}")
                if 'similarity' in result:
                    print(f"   Similarity: {result['similarity']} (type: {type(result['similarity'])})")
        except Exception as e:
            print(f"❌ FAILED: {e}")

if __name__ == "__main__":
    check_function()
