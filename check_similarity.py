#!/usr/bin/env python3
"""
Check vector search similarity scores
"""

import os
from dotenv import load_dotenv
from supabase import Client, create_client

load_dotenv()

def check_similarity():
    """Check similarity scores in vector search results"""
    
    supabase_url = os.getenv("SUPABASE_URL")
    supabase_key = os.getenv("SUPABASE_KEY")
    
    if not supabase_url or not supabase_key:
        print("❌ SUPABASE_URL or SUPABASE_KEY not found")
        return
    
    print("🔍 Checking Vector Search Similarity...")
    supabase = create_client(supabase_url, supabase_key)
    
    # Test with different match counts to see similarity ranges
    match_counts = [5, 10, 20]
    
    for match_count in match_counts:
        print(f"\n📊 Testing with match_count={match_count}")
        print("-" * 50)
        
        try:
            response = supabase.rpc("match_documents", {
                "query_embedding": [0.1] * 1536,  # Dummy embedding
                "user_id": 2,
                "match_count": match_count
            }).execute()
            
            if response.data:
                print(f"Found {len(response.data)} results:")
                for i, result in enumerate(response.data):
                    similarity = result.get('similarity', 0.0)
                    content_preview = result['content'][:50].replace('\n', ' ')
                    print(f"  {i+1}. Similarity: {similarity:.4f} | {content_preview}...")
                
                # Show similarity range
                similarities = [r.get('similarity', 0.0) for r in response.data]
                if similarities:
                    print(f"\nSimilarity Range:")
                    print(f"  - Highest: {max(similarities):.4f}")
                    print(f"  - Lowest:  {min(similarities):.4f}")
                    print(f"  - Average: {sum(similarities)/len(similarities):.4f}")
            else:
                print("No results found")
                
        except Exception as e:
            print(f"Error: {e}")
    
    print(f"\n🔍 How it works:")
    print("-" * 50)
    print("1. Uses OpenAI text-embedding-ada-002 (1536 dimensions)")
    print("2. Similarity = 1 - cosine_distance")
    print("3. Range: 0.0 (completely different) to 1.0 (identical)")
    print("4. NO similarity threshold - returns top N results by match_count")
    print("5. Uses ivfflat index with cosine similarity for fast search")
    
    print(f"\n⚠️  Current behavior:")
    print("- Returns ALL results up to match_count, regardless of similarity")
    print("- No minimum similarity threshold filtering")
    print("- May return irrelevant results if similarity is very low")

if __name__ == "__main__":
    check_similarity()
