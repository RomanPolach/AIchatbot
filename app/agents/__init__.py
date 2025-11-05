"""
Agents module for RAG functionality with xAI Grok integration.

This module provides:
- Tools for vector search and image retrieval
- Middleware for injecting base64 images into tool responses
- Agent configuration with xAI Grok model
"""

from .agent import create_rag_agent, get_rag_agent
from .tools import vector_search_tool, get_page_image_tool
from .middleware import ImageInjectionMiddleware

__all__ = [
    "create_rag_agent",
    "get_rag_agent", 
    "vector_search_tool",
    "get_page_image_tool",
    "ImageInjectionMiddleware"
]
