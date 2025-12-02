from langchain.tools import tool
from app.agents.database_subagent import create_database_subagent
from typing import Dict, Any

# Global database subagent instance
_database_subagent = None

def get_database_subagent():
    """Get or create the database subagent instance"""
    global _database_subagent
    if _database_subagent is None:
        _database_subagent = create_database_subagent()
    return _database_subagent

@tool
def database_query_tool(request: str) -> str:
    """
    Delegate database queries to a specialized database subagent.
    This tool handles SQL queries, schema inspection, and data retrieval.
    
    Use this when the user asks for:
    - Database information (counts, statistics, summaries)
    - Specific data retrieval from tables
    - Schema information about tables and columns
    - Any SQL query execution
    
    Examples:
    - "How many users are registered?"
    - "Show me recent posts"
    - "What documents does user 123 have?"
    - "Get all posts created in the last week"
    
    Args:
        request: Natural language request for database operations or queries
    """
    try:
        # Get the database subagent
        db_agent = get_database_subagent()
        
        # Invoke the subagent with the user's request
        result = db_agent.invoke({
            "messages": [{"role": "user", "content": request}]
        })
        
        # Extract the final response from the subagent
        if hasattr(result, 'messages') and result.messages:
            last_message = result.messages[-1]
            if hasattr(last_message, 'content'):
                return last_message.content
        elif hasattr(result, 'content'):
            return result.content
        else:
            return str(result)
            
    except Exception as e:
        return f"Error in database subagent: {str(e)}"
