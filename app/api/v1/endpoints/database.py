from fastapi import APIRouter, Depends, HTTPException
from app.dependencies import get_current_user
from app.db.supabase import get_supabase
from typing import List, Dict, Any

router = APIRouter()

@router.get("/database/tables", response_model=List[Dict[str, Any]])
async def get_available_tables(
    current_user: dict = Depends(get_current_user),
    supabase = Depends(get_supabase)
):
    """Get list of available database tables with their descriptions and columns"""
    try:
        # Use Supabase client's internal session to call OpenAPI endpoint
        # This uses the same authentication and headers as the client
        supabase_url = supabase.supabase_url
        openapi_url = f"{supabase_url}/rest/v1/"
        
        # Use the client's internal session for the request
        session = supabase.postgrest.session
        
        response = session.get(openapi_url)
        
        if response.status_code != 200:
            raise HTTPException(status_code=500, detail=f"Failed to access OpenAPI endpoint: {response.status_code}")
        
        openapi_spec = response.json()
        
        # Extract table definitions from OpenAPI spec
        tables_info = []
        
        if "definitions" in openapi_spec:
            for table_name, table_def in openapi_spec["definitions"].items():
                # Skip internal/system tables
                if table_name.startswith("pg_") or table_name.startswith("information_"):
                    continue
                
                # Get columns from properties
                columns = []
                if "properties" in table_def:
                    columns = list(table_def["properties"].keys())
                
                # Get description
                description = table_def.get("description", f"Table: {table_name}")
                
                tables_info.append({
                    "name": table_name,
                    "description": description,
                    "columns": columns
                })
        
        return tables_info
        
    except Exception as e:
        raise HTTPException(status_code=500, detail=f"Error retrieving table information: {str(e)}")
