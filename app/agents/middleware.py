from langchain.agents.middleware import AgentMiddleware
from langchain_core.messages import ToolMessage
from langchain.tools.tool_node import ToolCallRequest
from typing import Callable, Any, Dict, Union
from app.db.supabase import get_supabase
from app.db.user_scoped_supabase import UserScopedSupabase
import json

class ImageInjectionMiddleware(AgentMiddleware):
    """
    Middleware that intercepts get_page_image_tool results and injects 
    actual base64 images from the database for multimodal LLM consumption.
    """
    
    def __init__(self, supabase_client: Union[UserScopedSupabase, None] = None):
        super().__init__()
        self.supabase = supabase_client or get_supabase()
    
    def wrap_tool_call(
        self,
        request: ToolCallRequest,
        handler: Callable[[ToolCallRequest], ToolMessage]
    ) -> ToolMessage:
        """
        Intercept tool calls to inject base64 images for get_page_image_tool (sync version).
        """
        # Check if this is the get_page_image_tool
        if request.tool_call["name"] == "get_page_image_tool":
            try:
                # Execute the original tool call first
                result = handler(request)
                
                # Parse the tool arguments
                args = request.tool_call["args"]
                document_id = args.get("document_id")
                page_number = args.get("page_number")
                
                if not document_id or not page_number:
                    return result
                
                # Fetch the actual base64 image from database
                response = self.supabase.table("document_pages")\
                    .select("base64_image")\
                    .eq("document_id", document_id)\
                    .eq("page_number", page_number)\
                    .execute()
                
                if response.data and len(response.data) > 0 and response.data[0].get("base64_image"):
                    base64_image = response.data[0]["base64_image"]
                    
                    # Create multimodal content with both text and image
                    multimodal_content = [
                        {
                            "type": "text", 
                            "text": f"Page {page_number} from document {document_id}. Here's the visual content:"
                        },
                        {
                            "type": "image",
                            "source_type": "base64",
                            "mime_type": "image/png",  # Add required MIME type
                            "data": base64_image
                        }
                    ]
                    
                    # Return enhanced ToolMessage with multimodal content
                    return ToolMessage(
                        content=multimodal_content,
                        tool_call_id=request.tool_call["id"]
                    )
                else:
                    # No image found, return original result with error message
                    return ToolMessage(
                        content=f"Page {page_number} not found in document {document_id}",
                        tool_call_id=request.tool_call["id"]
                    )
                    
            except Exception as e:
                # If anything fails, return error message
                return ToolMessage(
                    content=f"Error retrieving page image: {str(e)}",
                    tool_call_id=request.tool_call["id"]
                )
        
        # For all other tools, just execute normally
        return handler(request)
    
    async def awrap_tool_call(
        self,
        request: ToolCallRequest,
        handler: Callable[[ToolCallRequest], Any]
    ) -> ToolMessage:
        """
        Intercept tool calls to inject base64 images for get_page_image_tool (async version).
        """
        # Check if this is the get_page_image_tool
        if request.tool_call["name"] == "get_page_image_tool":
            try:
                # Execute the original tool call first
                result = await handler(request)
                
                # Parse the tool arguments
                args = request.tool_call["args"]
                document_id = args.get("document_id")
                page_number = args.get("page_number")
                
                if not document_id or not page_number:
                    return result
                
                # Fetch the actual base64 image from database
                response = self.supabase.table("document_pages")\
                    .select("base64_image")\
                    .eq("document_id", document_id)\
                    .eq("page_number", page_number)\
                    .execute()
                
                if response.data and len(response.data) > 0 and response.data[0].get("base64_image"):
                    base64_image = response.data[0]["base64_image"]
                    
                    # Create multimodal content with both text and image
                    multimodal_content = [
                        {
                            "type": "text", 
                            "text": f"Page {page_number} from document {document_id}. Here's the visual content:"
                        },
                        {
                            "type": "image",
                            "source_type": "base64",
                            "mime_type": "image/png",  # Add required MIME type
                            "data": base64_image
                        }
                    ]
                    
                    # Return enhanced ToolMessage with multimodal content
                    return ToolMessage(
                        content=multimodal_content,
                        tool_call_id=request.tool_call["id"]
                    )
                else:
                    # No image found, return original result with error message
                    return ToolMessage(
                        content=f"Page {page_number} not found in document {document_id}",
                        tool_call_id=request.tool_call["id"]
                    )
                    
            except Exception as e:
                # If anything fails, return error message
                return ToolMessage(
                    content=f"Error retrieving page image: {str(e)}",
                    tool_call_id=request.tool_call["id"]
                )
        
        # For all other tools, just execute normally
        return await handler(request)
