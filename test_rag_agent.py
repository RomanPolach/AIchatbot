"""
Test script for the RAG Agent implementation.

This script tests:
1. Agent creation and initialization
2. Tool functionality
3. Middleware behavior
4. Basic chat endpoint functionality

Usage:
    python test_rag_agent.py

Make sure to set your XAI_API_KEY in .env before running.
"""

import asyncio
import os
from dotenv import load_dotenv

load_dotenv()

async def test_agent_creation():
    """Test agent creation and basic functionality"""
    print("🔧 Testing agent creation...")
    
    try:
        from app.agents.agent import create_rag_agent
        agent = create_rag_agent()
        print("✅ Agent created successfully")
        return agent
    except Exception as e:
        print(f"❌ Agent creation failed: {e}")
        return None

async def test_tools():
    """Test individual tool functionality"""
    print("\n🔧 Testing tools...")
    
    try:
        from app.agents.tools import vector_search_tool, get_page_image_tool
        
        # Test vector search tool
        print("Testing vector_search_tool...")
        result = vector_search_tool.invoke({"query": "test query"})
        print(f"✅ Vector search tool result: {result[0][:100]}...")
        
        # Test page image tool
        print("Testing get_page_image_tool...")
        result = get_page_image_tool.invoke({
            "document_id": "test-id", 
            "page_number": 1
        })
        print(f"✅ Page image tool result: {result}")
        
    except Exception as e:
        print(f"❌ Tool testing failed: {e}")

async def test_middleware():
    """Test middleware functionality"""
    print("\n🔧 Testing middleware...")
    
    try:
        from app.agents.middleware import ImageInjectionMiddleware
        from app.db.supabase import get_supabase
        
        middleware = ImageInjectionMiddleware()
        print("✅ ImageInjectionMiddleware created successfully")
        
    except Exception as e:
        print(f"❌ Middleware testing failed: {e}")

async def test_basic_chat():
    """Test basic chat functionality"""
    print("\n🔧 Testing basic chat...")
    
    try:
        from app.agents.agent import get_rag_agent
        
        agent = get_rag_agent()
        
        # Simple test query
        messages = [{"role": "user", "content": "Hello, can you help me?"}]
        response = await agent.ainvoke({"messages": messages})
        
        print("✅ Basic chat test completed")
        print(f"Response type: {type(response)}")
        
    except Exception as e:
        print(f"❌ Basic chat test failed: {e}")

async def main():
    """Run all tests"""
    print("🚀 Starting RAG Agent Tests")
    print("=" * 50)
    
    # Check environment variables
    required_vars = ["XAI_API_KEY", "OPENAI_API_KEY", "SUPABASE_URL", "SUPABASE_KEY"]
    missing_vars = [var for var in required_vars if not os.getenv(var)]
    
    if missing_vars:
        print(f"❌ Missing environment variables: {missing_vars}")
        print("Please set these in your .env file")
        return
    
    print("✅ Environment variables check passed")
    
    # Run tests
    agent = await test_agent_creation()
    await test_tools()
    await test_middleware()
    await test_basic_chat()
    
    print("\n" + "=" * 50)
    print("🏁 Testing completed!")

if __name__ == "__main__":
    asyncio.run(main())
