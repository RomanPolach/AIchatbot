from langchain.agents import create_agent
from langchain_xai import ChatXAI
from app.agents.tools import vector_search_tool, get_page_image_tool, get_full_document_tool, list_documents_tool, set_user_scoped_db
from app.agents.database_tools import get_database_schema, execute_query_tool
from app.agents.middleware import ImageInjectionMiddleware
from app.agents.system_prompts import MAIN_RAG_AGENT_PROMPT, DATABASE_SUBAGENT_PROMPT
from app.db.supabase import get_supabase
from app.db.user_scoped_supabase import UserScopedSupabase
from langgraph.checkpoint.memory import InMemorySaver
import os
from dotenv import load_dotenv
from deepagents import create_deep_agent
from langchain.agents.middleware import ModelCallLimitMiddleware, ToolCallLimitMiddleware

load_dotenv()


def create_rag_agent(user_id: str):
    """
    Create a RAG agent with xAI Grok model, document search tools, and a database subagent.
    """

    # Initialize xAI Grok 4 Fast Non-Reasoning model with search disabled
    model = ChatXAI(
        model="grok-4-fast-non-reasoning",
        api_key=os.getenv("XAI_API_KEY"),
        search_parameters=None  # Disable built-in search
    )

    # Create user-scoped Supabase client for automatic user filtering
    supabase = get_supabase()
    user_scoped_db = UserScopedSupabase(supabase, user_id)

    # Set the scoped database for tools to use
    set_user_scoped_db(user_scoped_db)

    # Create image injection middleware with scoped database
    image_middleware = ImageInjectionMiddleware(supabase_client=user_scoped_db)

    # Create checkpointer for memory persistence
    checkpointer = InMemorySaver()

    # Database subagent configuration
    database_subagent = {
        "name": "database",
        "description": "database subagent",
        "system_prompt": DATABASE_SUBAGENT_PROMPT,
        "tools": [get_database_schema, execute_query_tool],
        "model": "xai:grok-4-fast-non-reasoning"
    }

    # System prompt for the main agent
    system_prompt = MAIN_RAG_AGENT_PROMPT

    # Create the agent with tools, middleware, and checkpointer
    agent = create_deep_agent(
        model=model,
        tools=[vector_search_tool, get_page_image_tool, get_full_document_tool, list_documents_tool],
        subagents=[database_subagent],
        middleware=[
            image_middleware,
            ToolCallLimitMiddleware(
                tool_name="get_full_document_tool",  
                thread_limit=3,  
            )
        ],
        system_prompt=system_prompt,
        checkpointer=checkpointer
    )

    return agent


_rag_agents = {}


def get_rag_agent(user_id: str):
    """Get or create the RAG agent instance for a specific user"""
    global _rag_agents
    if user_id not in _rag_agents:
        _rag_agents[user_id] = create_rag_agent(user_id)
    return _rag_agents[user_id]
