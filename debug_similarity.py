#!/usr/bin/env python3
"""
Debug similarity scores from database
"""

import os
from dotenv import load_dotenv
from supabase import Client, create_client

load_dotenv()

def debug_similarity():
    """Check if similarity scores are actually returned"""
    
    supabase_url = os.getenv("SUPABASE_URL")
    supabase_key = os.getenv("SUPABASE_KEY")
    
    supabase = create_client(supabase_url, supabase_key)
    
    print("🔍 Checking if similarity scores are returned...")
    
    try:
        response = supabase.rpc("match_documents", {
            "query_embedding": [0.1] * 1536,
            "user_id": 2,
            "match_count": 3
        }).execute()
        
        if response.data:
            print(f"Found {len(response.data)} results:")
            for i, result in enumerate(response.data):
                print(f"\nResult {i+1}:")
                print(f"  Keys: {list(result.keys())}")
                if 'similarity' in result:
                    print(f"  Similarity: {result['similarity']}")
                else:
                    print(f"  ❌ NO SIMILARITY SCORE FOUND!")
                print(f"  Content preview: {result.get('content', '')[:100]}...")
        else:
            print("No results found")
            
    except Exception as e:
        print(f"Error: {e}")

if __name__ == "__main__":
    debug_similarity()
