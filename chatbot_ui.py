import streamlit as st
import requests
import json
from typing import Dict, List, Optional
import time

# Configure page
st.set_page_config(
    page_title="Document RAG Chatbot",
    page_icon="🤖",
    layout="wide",
    initial_sidebar_state="expanded"
)

# API Configuration
API_BASE_URL = "https://roman-e2d0frgzbdg5ecf7.westeurope-01.azurewebsites.net"  # Your real Azure app URL

def login(email: str, password: str) -> Optional[Dict]:
    """Login to the API and return token"""
    try:
        response = requests.post(
            f"{API_BASE_URL}/api/v1/login",
            json={"email": email, "password": password}
        )
        if response.status_code == 200:
            return response.json()
        else:
            # Show actual error from API
            error_data = response.json() if response.headers.get('content-type', '').startswith('application/json') else {}
            error_msg = error_data.get('detail', f"HTTP {response.status_code}: {response.text}")
            st.error(f"Login failed: {error_msg}")
            return None
    except Exception as e:
        st.error(f"Login failed: {str(e)}")
        return None

def chat_with_agent(message: str, token: str, session_id: Optional[str] = None) -> requests.Response:
    """Send message to RAG agent"""
    try:
        payload = {"query": message}
        if session_id:
            payload["session_id"] = session_id
        
        response = requests.post(
            f"{API_BASE_URL}/api/v1/chat",
            json=payload,
            headers={"Authorization": f"Bearer {token}"}
        )
        return response
    except Exception as e:
        st.error(f"Chat failed: {str(e)}")
        # Return a mock response with error
        class MockResponse:
            def __init__(self, error_msg):
                self.status_code = 500
                self.text = error_msg
            def json(self):
                return {"error": error_msg}
            @property
            def content(self):
                return {"error": error_msg}
        return MockResponse(str(e))

def render_login_sidebar():
    """Render login form in sidebar"""
    with st.sidebar:
        st.title("🔐 Login")
        
        # Check if already logged in
        if "token" in st.session_state and "user" in st.session_state:
            st.success(f"✅ Logged in as {st.session_state.user['email']}")
            
            if st.button("Logout", type="secondary"):
                del st.session_state.token
                del st.session_state.user
                if "session_id" in st.session_state:
                    del st.session_state.session_id
                if "messages" in st.session_state:
                    del st.session_state.messages
                st.rerun()
            return True
        
        # Login form
        with st.form("login_form"):
            email = st.text_input("Email", key="login_email")
            password = st.text_input("Password", type="password", key="login_password")
            submitted = st.form_submit_button("Login", type="primary")
            
            if submitted:
                if not email or not password:
                    st.error("Please fill in all fields")
                    return False
                
                result = login(email, password)
                if result:
                    st.session_state.token = result["access_token"]
                    st.session_state.user = {"email": email}
                    st.success("Login successful!")
                    time.sleep(1)
                    st.rerun()
                # Error is now shown in the login() function
        
        return False

def render_chat_interface():
    """Render the main chat interface"""
    st.title("🤖 Document RAG Chatbot")
    st.markdown("Ask questions about your uploaded documents!")
    
    # Initialize chat history and session
    if "messages" not in st.session_state:
        st.session_state.messages = []
    if "session_id" not in st.session_state:
        st.session_state.session_id = None
    
    # Display chat messages
    for message in st.session_state.messages:
        with st.chat_message(message["role"]):
            if message["role"] == "assistant":
                # Handle multimodal content (text + images)
                if isinstance(message["content"], list):
                    for item in message["content"]:
                        if item["type"] == "text":
                            st.markdown(item["text"])
                        elif item["type"] == "image":
                            st.image(item["data"], caption="Document page")
                else:
                    st.markdown(message["content"])
            else:
                st.markdown(message["content"])
    
    # Chat input
    if prompt := st.chat_input("Ask about your documents..."):
        # Add user message
        st.session_state.messages.append({"role": "user", "content": prompt})
        with st.chat_message("user"):
            st.markdown(prompt)
        
        # Get assistant response
        with st.chat_message("assistant"):
            with st.spinner("Thinking..."):
                response = chat_with_agent(prompt, st.session_state.token, st.session_state.session_id)
                
                if response.status_code >= 400:
                    try:
                        error_data = response.json()
                        error_msg = error_data.get('detail', response.text)
                    except:
                        error_msg = response.text
                    st.error(f"API Error {response.status_code}: {error_msg}")
                else:
                    # Parse JSON response
                    try:
                        response_data = response.json()
                    except:
                        st.error("Invalid JSON response from API")
                        return
                    
                    # Store session_id for next requests
                    if "session_id" in response_data:
                        st.session_state.session_id = response_data["session_id"]
                    
                    # Handle actual response content
                    content = response_data.get("answer")  # Changed from 'content' to 'answer'
                    
                    if not content:
                        st.error("Empty response from API")
                    else:
                        # Display content (handle multimodal)
                        if isinstance(content, list):
                            for item in content:
                                if item["type"] == "text":
                                    st.markdown(item["text"])
                                elif item["type"] == "image":
                                    st.image(item["data"], caption="Document page")
                        else:
                            st.markdown(content)
                        
                        # Add to chat history
                        st.session_state.messages.append({"role": "assistant", "content": content})

def main():
    """Main application"""
    # Render login sidebar
    is_logged_in = render_login_sidebar()
    
    # Only show chat if logged in
    if is_logged_in:
        render_chat_interface()
    else:
        # Show welcome page
        st.markdown("""
        # 🤖 Document RAG Chatbot
        
        Please login to start chatting with your documents.
        
        ## Features:
        - 📚 Search through your uploaded documents
        - 🖼️ View relevant document pages
        - 🧠 AI-powered answers with context
        - 🔍 Semantic search capabilities
        
        **Login using the sidebar to get started!**
        """)

if __name__ == "__main__":
    main()
