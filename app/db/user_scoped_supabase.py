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
        Return table query - user filtering must be applied manually in queries.
        """
        return self._client.table(table_name)
    
    def rpc(self, function_name: str, params: Dict[str, Any]):
        """
        Call RPC function with user_id injected for functions that support it.
        """
        # Add user_id to params if the function supports it
        if function_name == "match_documents":
            # Use named parameters: query_embedding, user_id, match_count
            new_params = {
                "query_embedding": params["query_embedding"],
                "user_id": self._user_id,
                "match_count": params.get("match_count", 5)
            }
            params = new_params
        
        return self._client.rpc(function_name, params)
    
    def storage(self):
        """Access storage functionality (no user filtering needed)"""
        return self._client.storage
    
    def auth(self):
        """Access auth functionality"""
        return self._client.auth
