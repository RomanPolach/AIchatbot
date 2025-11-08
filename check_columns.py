#!/usr/bin/env python3
"""
Check actual column names in tables
"""

import os
from dotenv import load_dotenv
from supabase import Client, create_client

load_dotenv()

def check_columns():
    """Check actual column names"""
    
    supabase_url = os.getenv("SUPABASE_URL")
    supabase_key = os.getenv("SUPABASE_KEY")
    
    if not supabase_url or not supabase_key:
        print("❌ SUPABASE_URL or SUPABASE_KEY not found")
        return
    
    print("🔍 Connecting to Supabase...")
    supabase = create_client(supabase_url, supabase_key)
    
    tables = ["documents", "document_chunks", "document_pages"]
    
    for table in tables:
        print(f"\n📋 Table: {table}")
        print("-" * 40)
        
        try:
            response = supabase.table(table).select("*").limit(1).execute()
            
            if response.data:
                sample = response.data[0]
                print("Columns:")
                for col in sample.keys():
                    print(f"  - {col}")
            else:
                print("No data found")
                
        except Exception as e:
            print(f"Error: {e}")

if __name__ == "__main__":
    check_columns()
