#!/usr/bin/env python3
"""
Database Inspection Script
Check what's actually in your Supabase database
"""

import os
from dotenv import load_dotenv
from supabase import Client, create_client
import json

load_dotenv()

def inspect_database():
    """Inspect the actual database structure and data"""
    
    # Connect to Supabase
    supabase_url = os.getenv("SUPABASE_URL")
    supabase_key = os.getenv("SUPABASE_KEY")
    
    if not supabase_url or not supabase_key:
        print("❌ SUPABASE_URL or SUPABASE_KEY not found in environment")
        return
    
    print("🔍 Connecting to Supabase...")
    supabase = create_client(supabase_url, supabase_key)
    
    print("\n" + "="*60)
    print("DATABASE INSPECTION REPORT")
    print("="*60)
    
    # Check tables
    tables_to_check = [
        "users",
        "documents", 
        "document_pages",
        "document_chunks"
    ]
    
    for table in tables_to_check:
        print(f"\n📋 Table: {table}")
        print("-" * 40)
        
        try:
            # Get table structure
            response = supabase.table(table).select("*").limit(1).execute()
            
            if response.data:
                # Show column names and sample data
                sample = response.data[0]
                print("Columns:")
                for col, value in sample.items():
                    col_type = type(value).__name__
                    print(f"  - {col}: {col_type} = {repr(value)[:50]}")
                
                # Get row count
                count_response = supabase.table(table).select("id", count="exact").execute()
                row_count = count_response.count if hasattr(count_response, 'count') else len(response.data)
                print(f"Row count: {row_count}")
                
                # Show first few rows
                print("Sample data:")
                for i, row in enumerate(response.data[:3]):
                    print(f"  Row {i+1}: {json.dumps(row, indent=2, default=str)}")
                    
            else:
                print("❌ No data found or table doesn't exist")
                
        except Exception as e:
            print(f"❌ Error accessing table: {str(e)}")
    
    # Check specific constraints and indexes
    print(f"\n🔍 Checking constraints and indexes...")
    print("-" * 40)
    
    # Try to get info about document_pages user_id column
    try:
        response = supabase.table("document_pages").select("user_id").execute()
        if response.data:
            user_ids = set()
            for row in response.data:
                user_ids.add(row.get('user_id'))
            print(f"document_pages.user_id values found: {sorted(user_ids)}")
    except Exception as e:
        print(f"Error checking document_pages.user_id: {e}")
    
    # Check documents user_id column
    try:
        response = supabase.table("documents").select("user_id").execute()
        if response.data:
            user_ids = set()
            for row in response.data:
                user_ids.add(row.get('user_id'))
            print(f"documents.user_id values found: {sorted(user_ids)}")
    except Exception as e:
        print(f"Error checking documents.user_id: {e}")
    
    # Check if match_documents function exists
    print(f"\n🔍 Checking match_documents function...")
    print("-" * 40)
    
    try:
        # Try to call the function with dummy data
        response = supabase.rpc("match_documents", {
            "query_embedding": [0.1] * 1536,
            "match_count": 1
        }).execute()
        
        if response.data is not None:
            print("✅ match_documents function exists and works")
            print(f"Sample response: {len(response.data)} results returned")
        else:
            print("⚠️ match_documents function exists but returned no data")
            
    except Exception as e:
        print(f"❌ match_documents function error: {str(e)}")
        print("This might indicate the function doesn't exist or has wrong parameters")
    
    print("\n" + "="*60)
    print("INSPECTION COMPLETE")
    print("="*60)

if __name__ == "__main__":
    inspect_database()
