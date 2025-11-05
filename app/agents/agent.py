from langchain.agents import create_agent
from langchain_xai import ChatXAI
from app.agents.tools import vector_search_tool, get_page_image_tool
from app.agents.middleware import ImageInjectionMiddleware
from app.db.supabase import get_supabase
import os
from dotenv import load_dotenv

load_dotenv()

def create_rag_agent():
    """
    Create a RAG agent with xAI Grok model, document search tools, and image injection middleware.
    """
    
    # Initialize xAI Grok 4 Fast Non-Reasoning model with search disabled
    model = ChatXAI(
        model="grok-4-fast-non-reasoning",
        api_key=os.getenv("XAI_API_KEY"),
        search_parameters=None  # Disable built-in search
    )
    
    # Create image injection middleware
    image_middleware = ImageInjectionMiddleware(supabase_client=get_supabase())
    
    # System prompt for the agent
    system_prompt = """You are a helpful assistant with access to a document database and image retrieval capabilities.

You have two tools available:
1. vector_search_tool: Search for relevant text content in documents using semantic search
2. get_page_image_tool: Retrieve visual images of specific pages from documents

When answering user questions:
1. First use vector_search_tool to find relevant text content
2. If visual information would be helpful, use get_page_image_tool to see the actual page images
3. Combine information from both text and images to provide comprehensive answers
4. Always cite your sources by mentioning document names and page numbers

The documents contain various information that users may ask about. Be thorough but concise in your responses."""
    
    # Create the agent with tools and middleware
    agent = create_agent(
        model=model,
        tools=[vector_search_tool, get_page_image_tool],
        middleware=[image_middleware],
        system_prompt=system_prompt
    )
    
    return agent

# Global agent instance (could be moved to a dependency injection pattern)
_rag_agent = None

def get_rag_agent():
    """Get or create the RAG agent instance"""
    global _rag_agent
    if _rag_agent is None:
        _rag_agent = create_rag_agent()
    return _rag_agent
