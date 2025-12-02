from langchain.agents import create_agent
from langchain_xai import ChatXAI
from app.agents.database_tools import get_database_schema, execute_query_tool
from app.agents.system_prompts import DATABASE_SUBAGENT_PROMPT
from langchain.agents.middleware import ToolCallLimitMiddleware
import os
from dotenv import load_dotenv

load_dotenv()

def create_database_subagent() -> any:
    """
    Create a specialized database subagent for SQL queries and schema inspection.
    This subagent has access to database tools and can execute SELECT queries.
    """
    
    # Initialize xAI Grok model for the database subagent
    model = ChatXAI(
        model="grok-4-fast-non-reasoning",
        api_key=os.getenv("XAI_API_KEY"),
        search_parameters=None  # Disable built-in search
    )
    
    # System prompt specifically for database operations
    system_prompt = DATABASE_SUBAGENT_PROMPT
    
    # Create the database subagent with its tools
    database_agent = create_agent(
        model=model,
        tools=[get_database_schema, execute_query_tool],
        middleware=[
            ToolCallLimitMiddleware(
                tool_name="execute_query_tool",
                thread_limit=10,  # Allow multiple query attempts
                on_limit="error"
            )
        ],
        system_prompt=system_prompt
    )
    
    return database_agent
