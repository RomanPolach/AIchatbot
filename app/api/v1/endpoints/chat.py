from fastapi import APIRouter, Depends, HTTPException
from pydantic import BaseModel
from typing import Optional, List, Dict, Any
from app.dependencies import get_current_user
from app.agents.agent import get_rag_agent

router = APIRouter()

class ChatRequest(BaseModel):
    query: str
    session_id: Optional[str] = None

class ChatResponse(BaseModel):
    answer: str
    sources: List[Dict[str, Any]]
    session_id: str

@router.post("/chat", response_model=ChatResponse)
async def chat_with_agent(
    request: ChatRequest,
    current_user: dict = Depends(get_current_user)
):
    """
    Chat with the RAG agent that can search documents and retrieve images.
    
    The agent will:
    1. Search through document chunks for relevant text
    2. Retrieve page images when visual information is needed
    3. Provide comprehensive answers with source citations
    
    Requires valid JWT authentication.
    """
    # Get the RAG agent
    agent = get_rag_agent()
    
    # Prepare the user message
    messages = [{"role": "user", "content": request.query}]
    
    # Invoke the agent
    response = await agent.ainvoke({"messages": messages})
    
    # Extract the answer and sources from the response
    answer = ""
    sources = []
    
    # Get the last assistant message
    if response.get("messages"):
        last_message = response["messages"][-1]
        if hasattr(last_message, 'content'):
            if isinstance(last_message.content, list):
                # Handle multimodal content
                text_content = ""
                for item in last_message.content:
                    if item.get("type") == "text":
                        text_content += item.get("text", "")
                answer = text_content
            else:
                answer = str(last_message.content)
        else:
            answer = str(last_message)
    
    # Extract sources from tool results if available
    for message in response.get("messages", []):
        if hasattr(message, 'artifact') and message.artifact:
            if isinstance(message.artifact, list):
                sources.extend(message.artifact)
            else:
                sources.append(message.artifact)
    
    # Generate or reuse session ID
    session_id = request.session_id or f"session_{current_user['id']}_{hash(request.query)}"
    
    return ChatResponse(
        answer=answer or "I apologize, but I couldn't generate a response. Please try again.",
        sources=sources,
        session_id=session_id
    )
