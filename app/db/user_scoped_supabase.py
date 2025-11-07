from supabase import Client
from typing import Dict, Any, List, Optional


class UserScopedSupabase:
    """
    Supabase client wrapper that automatically filters queries by user_id.
    Used for agent tools to ensure user data isolation.
    """
    
    def __init__(self, supabase_client: Client, user_id: str):
        self._client = supabase_client
        self._user_id = user_id
    
    def table(self, table_name: str):
        """
        Return table query with automatic user_id filter for user-specific tables.
        """
        query = self._client.table(table_name)
        
        # Automatically apply user_id filter to tables that have it
        if table_name in ["documents", "document_chunks", "document_pages"]:
            return query.eq("user_id", self._user_id)
        
        return query
    
    def rpc(self, function_name: str, params: Dict[str, Any]):
        """
        Call RPC function with user_id injected for functions that support it.
        """
        # Add user_id to params if the function supports it
        if function_name == "match_documents":
            params["user_id"] = self._user_id
        
        return self._client.rpc(function_name, params)
    
    def storage(self):
        """Access storage functionality (no user filtering needed)"""
        return self._client.storage
    
    def auth(self):
        """Access auth functionality"""
        return self._client.auth
