#!/usr/bin/env python3
"""
Test the actual search with the query "Jak přenesení čísla"
"""

import os
from dotenv import load_dotenv
from supabase import Client, create_client
from langchain_openai import OpenAIEmbeddings
from app.db.user_scoped_supabase import UserScopedSupabase

load_dotenv()

def test_search():
    """Test the search with the specific query"""
    
    print("🔍 TESTING SEARCH: 'Jak přenesení čísla'")
    print("=" * 50)
    
    # Setup
    supabase_url = os.getenv("SUPABASE_URL")
    supabase_key = os.getenv("SUPABASE_KEY")
    openai_key = os.getenv("OPENAI_API_KEY")
    
    if not all([supabase_url, supabase_key, openai_key]):
        print("❌ Missing environment variables")
        return
    
    # Create clients
    supabase = create_client(supabase_url, supabase_key)
    embeddings = OpenAIEmbeddings(openai_api_key=openai_key)
    user_scoped_db = UserScopedSupabase(supabase, "4")  # User ID 4
    
    # Test query
    query = "Jak přenesení čísla"
    print(f"\n📝 Query: {query}")
    
    # Generate embedding
    print("\n1. Generating embedding...")
    try:
        query_embedding = embeddings.embed_query(query)
        print(f"✅ Embedding generated: {len(query_embedding)} dimensions")
    except Exception as e:
        print(f"❌ Embedding failed: {e}")
        return
    
    # Call vector search
    print("\n2. Calling vector search...")
    try:
        response = user_scoped_db.rpc("match_documents", {
            "query_embedding": query_embedding,
            "match_count": 5
        }).execute()
        
        if not response.data:
            print("❌ No results returned")
            return
        
        print(f"✅ Got {len(response.data)} raw results")
        
        # Show raw results with similarities
        print("\n3. Raw results:")
        for i, doc in enumerate(response.data):
            similarity = doc['similarity']
            content_preview = doc['content'][:100].replace('\n', ' ')
            print(f"   {i+1}. Similarity: {similarity:.3f} | {content_preview}...")
        
        # Apply similarity threshold (0.7)
        print("\n4. Applying similarity threshold (0.7)...")
        threshold = 0.7
        filtered = [doc for doc in response.data if doc['similarity'] >= threshold]
        
        if not filtered:
            similarities = [f"{doc['similarity']:.3f}" for doc in response.data]
            print(f"❌ No results met threshold. Got similarities: {', '.join(similarities)}")
            return
        
        print(f"✅ {len(filtered)} results passed threshold")
        
        # Show final results
        print("\n5. Final results:")
        for i, doc in enumerate(filtered):
            metadata = doc.get('metadata', {})
            similarity = doc['similarity']
            content = doc['content'][:200].replace('\n', ' ')
            print(f"\n   Result {i+1}:")
            print(f"   File: {metadata.get('file_name', 'Unknown')}")
            print(f"   Similarity: {similarity:.3f}")
            print(f"   Content: {content}...")
        
    except Exception as e:
        print(f"❌ Search failed: {e}")
        import traceback
        traceback.print_exc()
        return
    
    print("\n" + "=" * 50)
    print("SEARCH TEST COMPLETE")

if __name__ == "__main__":
    test_search()
