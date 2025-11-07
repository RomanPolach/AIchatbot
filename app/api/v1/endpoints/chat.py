from fastapi import APIRouter, Depends, HTTPException, Request
from fastapi.responses import HTMLResponse, Response
from pydantic import BaseModel
from typing import Optional, List, Dict, Any
import httpx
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
    # Get the RAG agent for the current user
    agent = get_rag_agent(user_id=current_user["id"])
    
    # Prepare the user message
    messages = [{"role": "user", "content": request.query}]
    
    # Generate or reuse session ID
    session_id = request.session_id or f"session_{current_user['id']}_{hash(request.query)}"
    
    # Invoke the agent with thread configuration for memory
    config = {"configurable": {"thread_id": session_id}}
    response = await agent.ainvoke({"messages": messages}, config)
    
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
    
    return ChatResponse(
        answer=answer or "I apologize, but I couldn't generate a response. Please try again.",
        sources=sources,
        session_id=session_id
    )

@router.get("/chatbot", response_class=HTMLResponse)
async def chatbot_proxy():
    """Serve Streamlit chatbot as HTML page"""
    streamlit_url = "http://localhost:8501"
    
    try:
        async with httpx.AsyncClient() as client:
            response = await client.get(f"{streamlit_url}/")
            if response.status_code == 200:
                # Rewrite URLs to work under /chatbot prefix
                html_content = response.text
                # Replace static asset paths
                html_content = html_content.replace('href="/', 'href="/api/v1/chatbot/_static/')
                html_content = html_content.replace('src="/', 'src="/api/v1/chatbot/_static/')
                # Replace API calls
                html_content = html_content.replace('"_static/', '"/api/v1/chatbot/_static/')
                
                return HTMLResponse(content=html_content)
            else:
                raise HTTPException(status_code=response.status_code, detail="Streamlit not available")
    except Exception as e:
        raise HTTPException(status_code=503, detail=f"Streamlit service unavailable: {str(e)}")

@router.api_route("/chatbot/{path:path}", methods=["GET", "POST", "PUT", "DELETE"])
async def chatbot_static_proxy(request: Request, path: str):
    """Proxy for Streamlit static assets and API calls"""
    streamlit_url = "http://localhost:8501"
    
    try:
        async with httpx.AsyncClient() as client:
            # Build the full URL for Streamlit
            streamlit_full_url = f"{streamlit_url}/{path}"
            
            # Forward the request
            if request.method == "GET":
                response = await client.get(streamlit_full_url, params=request.query_params)
            elif request.method == "POST":
                body = await request.body()
                response = await client.post(streamlit_full_url, content=body, headers=dict(request.headers))
            else:
                # Handle other methods as needed
                response = await client.request(request.method, streamlit_full_url)
            
            return Response(content=response.content, status_code=response.status_code, media_type=response.headers.get("content-type", "text/html"))
            
    except Exception as e:
        raise HTTPException(status_code=503, detail=f"Streamlit service unavailable: {str(e)}")
