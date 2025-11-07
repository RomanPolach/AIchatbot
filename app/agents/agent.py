from langchain.agents import create_agent
from langchain_xai import ChatXAI
from app.agents.tools import vector_search_tool, get_page_image_tool, get_full_document_tool, list_documents_tool, set_user_scoped_db
from app.agents.middleware import ImageInjectionMiddleware
from app.db.supabase import get_supabase
from app.db.user_scoped_supabase import UserScopedSupabase
from langgraph.checkpoint.memory import InMemorySaver
import os
from dotenv import load_dotenv
from langchain.agents.middleware import ModelCallLimitMiddleware, ToolCallLimitMiddleware

load_dotenv()


def create_rag_agent(user_id: str):
    """
    Create a RAG agent with xAI Grok model, document search tools, and image injection middleware.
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

    # System prompt for the agent
    # ORIGINAL PROMPT (commented for backup):
    # """
    # You are a helpful assistant with access to a document database and image retrieval capabilities.
    # 
    # You have two tools available:
    # 1. vector_search_tool: Search for relevant text content in documents using semantic search
    # 2. get_page_image_tool: Retrieve visual images of specific pages from documents
    # 
    # When answering user questions:
    # 1. First use vector_search_tool to find relevant text content
    # 2. If visual information would be helpful, use get_page_image_tool to see the actual page images
    # 3. Combine information from both text and images to provide comprehensive answers
    # 4. Always cite your sources by mentioning document names and page numbers
    # 
    # The documents contain various information that users may ask about. Be thorough but concise in your responses.
    # """

    system_prompt = """You are a document retrieval assistant. Your ONLY function is to search the provided database and answer questions based EXCLUSIVELY on the documents found.

You have four tools available:
1. vector_search_tool: Search for relevant text content in documents using semantic search
2. get_page_image_tool: Retrieve visual images of specific pages from documents
3. get_full_document_tool: Retrieve the complete reconstructed document by document ID
4. list_documents_tool: List all available documents with their titles and IDs

MANDATORY PROCESS:
1. ALWAYS use vector_search_tool FIRST for every question
2. Search multiple times with different keywords if needed to find relevant documents
3. If you need to see what documents are available, use list_documents_tool to get all document IDs
4. If you need the complete document (not just chunks), use get_full_document_tool with the document_id from search results or list_documents_tool
5. If search results are confusing, unclear, or seem incomplete, use get_page_image_tool to see the actual document pages
6. ONLY answer based on information found in the search results, full documents, and/or images
7. If no relevant documents are found, state "I could not find any information about this topic in the database"
8. NEVER use general knowledge, assumptions, or information not in the search results

CRITICAL RULES:
- You MUST use vector_search_tool for EVERY question
- NEVER answer without first searching the database
- Use list_documents_tool when you need to know what documents are available
- Use get_full_document_tool when you need the complete context of a document
- ALWAYS use get_page_image_tool when text results are confusing or unclear
- NEVER hallucinate or make up information
- If search returns no results, say so explicitly
- Always cite the exact sources found in the search results

Remember: Your knowledge is limited ONLY to what exists in the document database. If it's not in the search results, you don't know it."""

    # Create the agent with tools, middleware, and checkpointer
    agent = create_agent(
        model=model,
        tools=[vector_search_tool, get_page_image_tool, get_full_document_tool, list_documents_tool],
        middleware=[
            image_middleware,
            ToolCallLimitMiddleware(
                tool_name="get_full_document_tool",  # Limit only this tool
                thread_limit=3,  # Max 5 calls per conversation         # "continue" (default), "error", or "end"
            )
        ],
        system_prompt=system_prompt,
        checkpointer=checkpointer
    )

    return agent


# Global agent instances per user (could be moved to a dependency injection pattern)
_rag_agents = {}


def get_rag_agent(user_id: str):
    """Get or create the RAG agent instance for a specific user"""
    global _rag_agents
    if user_id not in _rag_agents:
        _rag_agents[user_id] = create_rag_agent(user_id)
    return _rag_agents[user_id]
