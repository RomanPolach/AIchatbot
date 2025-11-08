#!/usr/bin/env python3
"""
Thorough test of vector search to debug the similarity issue
"""

import os
from dotenv import load_dotenv
from supabase import Client, create_client
from langchain_openai import OpenAIEmbeddings

load_dotenv()

def test_vector_search():
    """Test vector search step by step"""
    
    print("🔍 TESTING VECTOR SEARCH STEP BY STEP")
    print("=" * 50)
    
    # Step 1: Test embeddings
    print("\n1. Testing OpenAI embeddings...")
    try:
        embeddings = OpenAIEmbeddings(openai_api_key=os.getenv("OPENAI_API_KEY"))
        query = "test query"
        query_embedding = embeddings.embed_query(query)
        print(f"✅ Embedding generated: {len(query_embedding)} dimensions")
        print(f"   First 5 values: {query_embedding[:5]}")
    except Exception as e:
        print(f"❌ Embedding failed: {e}")
        return
    
    # Step 2: Test database connection
    print("\n2. Testing database connection...")
    try:
        supabase_url = os.getenv("SUPABASE_URL")
        supabase_key = os.getenv("SUPABASE_KEY")
        supabase = create_client(supabase_url, supabase_key)
        print("✅ Database connected")
    except Exception as e:
        print(f"❌ Database connection failed: {e}")
        return
    
    # Step 3: Test match_documents function directly
    print("\n3. Testing match_documents function...")
    try:
        response = supabase.rpc("match_documents", query_embedding, 2, 3).execute()
        print(f"✅ Function called successfully")
        print(f"   Response type: {type(response)}")
        print(f"   Has data: {hasattr(response, 'data')}")
        
        if hasattr(response, 'data') and response.data:
            print(f"   Results count: {len(response.data)}")
            
            # Step 4: Analyze result structure
            print("\n4. Analyzing result structure...")
            for i, result in enumerate(response.data[:2]):  # Check first 2 results
                print(f"\n   Result {i+1}:")
                print(f"   Type: {type(result)}")
                print(f"   Keys: {list(result.keys()) if isinstance(result, dict) else 'Not a dict'}")
                
                if isinstance(result, dict):
                    if 'similarity' in result:
                        similarity = result['similarity']
                        print(f"   Similarity: {similarity} (type: {type(similarity)})")
                        print(f"   Similarity formatted: {float(similarity):.3f}")
                    else:
                        print(f"   ❌ No 'similarity' key found!")
                    
                    if 'content' in result:
                        content = result['content']
                        print(f"   Content length: {len(content)}")
                        print(f"   Content preview: {content[:50].replace(chr(10), ' ')}...")
                    else:
                        print(f"   ❌ No 'content' key found!")
                else:
                    print(f"   ❌ Result is not a dictionary: {result}")
        else:
            print("   ❌ No data returned from function")
            
    except Exception as e:
        print(f"❌ Function call failed: {e}")
        print(f"   Error type: {type(e)}")
        return
    
    print("\n" + "=" * 50)
    print("TEST COMPLETE")

if __name__ == "__main__":
    test_vector_search()
