import streamlit as st
import json
from typing import Dict, List, Optional
import time
import uuid
import random
import os
from dotenv import load_dotenv

# Import the installed generated client
from document_api import Configuration, ApiClient
from document_api.api.authentication_api import AuthenticationApi
from document_api.api.chat_api import ChatApi
from document_api.api.documents_api import DocumentsApi
from document_api.api.database_api import DatabaseApi
from document_api.models.user_login import UserLogin
from document_api.models.chat_request import ChatRequest

# Load environment variables
load_dotenv()

# Configure page
st.set_page_config(
    page_title="AI Document Assistant",
    page_icon="🤖",
    layout="wide",
    initial_sidebar_state="expanded"
)

# Get API base URL from environment
API_BASE_URL = os.getenv("API_BASE_URL", "http://localhost:8000")

# Initialize API client based on session state
# If user is logged in, use authenticated client; otherwise use unauthenticated
config = Configuration()
config.host = API_BASE_URL

# Check if we have a token in session state and set it
if 'token' in st.session_state and st.session_state.token:
    config.access_token = st.session_state.token

api_client = ApiClient(configuration=config)

# Initialize API classes (will be authenticated if token exists)
auth_api = AuthenticationApi(api_client)
chat_api = ChatApi(api_client)
docs_api = DocumentsApi(api_client)
database_api = DatabaseApi(api_client)

def login(email: str, password: str) -> Optional[Dict]:
    """Authenticate user and return access token"""
    try:
        login_data = UserLogin(email=email, password=password)
        token_response = auth_api.login_api_v1_login_post(login_data)
        
        # Store token in session state so it persists across Streamlit reruns
        st.session_state.token = token_response.access_token
        
        return {
            "access_token": token_response.access_token,
            "token_type": token_response.token_type
        }
    except Exception as e:
        st.error(f"Login failed: {str(e)}")
        return None

def chat_with_agent(message: str, token: str, session_id: Optional[str] = None):
    """Send message to AI assistant for document analysis"""
    try:
        chat_request = ChatRequest(query=message, session_id=session_id)
        return chat_api.chat_with_agent_api_v1_chat_post(chat_request)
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

def get_user_documents(token: str):
    """Retrieve user's uploaded document library"""
    try:
        return docs_api.get_documents_api_v1_documents_get()
    except Exception as e:
        st.error(f"Error fetching documents: {str(e)}")
        return []

def get_database_tables(token: str):
    """Fetch accessible database schema information"""
    try:
        return database_api.get_available_tables_api_v1_database_tables_get()
    except Exception as e:
        st.error(f"Error fetching database tables: {str(e)}")
        return []

def delete_document(document_id: str, token: str) -> bool:
    """Remove document from user's library"""
    try:
        docs_api.delete_document_api_v1_documents_document_id_delete(document_id)
        return True
    except Exception as e:
        st.error(f"Error deleting document: {str(e)}")
        return False

def upload_document(file, token: str):
    """Upload and process PDF document for AI analysis"""
    try:
        file_content = file.getvalue()
        return docs_api.upload_document_api_v1_documents_upload_post(file=(file.name, file_content, "application/pdf"))
    except Exception as e:
        st.error(f"Upload error: {str(e)}")
        return None

def render_file_management(token: str):
    """Render document library and database explorer in sidebar"""
    with st.sidebar:
        st.markdown("---")
        st.subheader("📚 Document Library")
        
        # Upload section
        with st.expander("📤 Upload PDF for Analysis", expanded=False):
            uploaded_file = st.file_uploader(
                "Choose PDF file",
                type="pdf",
                key="document_upload"
            )
            if uploaded_file and st.button("Upload", type="primary", key="upload_btn"):
                with st.spinner("Uploading and processing..."):
                    result = upload_document(uploaded_file, token)
                    if result:
                        st.success(f"✅ Uploaded: {result.file_name}")
                        st.rerun()
        
        st.markdown("")  # Add spacing
        st.markdown("")  # Add more spacing
        
        # Documents list
        st.markdown("**📄 Your Documents:**")
        documents = get_user_documents(token)
        
        if documents:
            for doc in documents:
                col1, col2 = st.columns([4, 1], vertical_alignment="center")
                with col1:
                    st.write(f"📄 {doc.file_name}")
                with col2:
                    if st.button("🗑️", key=f"delete_{doc.id}", help="Delete document"):
                        if delete_document(doc.id, token):
                            st.success("Deleted!")
                            st.rerun()
        else:
            st.info("No documents uploaded yet")
        
        # Database explorer section
        st.markdown("---")
        st.subheader("🗃️ Database Explorer")
        
        with st.expander("📋 Schema Information", expanded=False):
            tables = get_database_tables(token)
            
            if tables:
                for table in tables:
                    with st.expander(f"🔧 {table['name']}", expanded=False):
                        st.markdown(f"**Description:** {table['description']}")
                        st.markdown("**Columns:**")
                        if table['columns']:
                            for col in table['columns']:
                                st.write(f"• `{col}`")
                        else:
                            st.write("No columns accessible")
            else:
                st.info("No database tables accessible")

def render_login_sidebar():
    """Render authentication panel with user dashboard"""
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
            
            # Show file management after login
            render_file_management(st.session_state.token)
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
    """Render AI assistant interface with multimodal support"""
    st.title("🤖 AI Document Assistant")
    st.markdown("Chat with your documents using AI - get answers, see relevant pages, and explore your data!")
    
    # Initialize chat history and session
    if "messages" not in st.session_state:
        st.session_state.messages = []
    if "session_id" not in st.session_state:
        # Generate random unique session ID
        st.session_state.session_id = str(uuid.uuid4())
    
    # Session ID configuration in sidebar
    st.sidebar.markdown("---")
    
    # Generate new session button
    if st.sidebar.button("Generate New Session"):
        st.session_state.session_id = str(uuid.uuid4())
        st.session_state.messages = []  # Clear chat for new session
        st.rerun()
    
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
    if prompt := st.chat_input("Ask about your documents or database..."):
        # Add user message
        st.session_state.messages.append({"role": "user", "content": prompt})
        with st.chat_message("user"):
            st.markdown(prompt)
        
        # Get assistant response
        with st.chat_message("assistant"):
            with st.spinner("Thinking..."):
                try:
                    response = chat_with_agent(prompt, st.session_state.token, st.session_state.session_id)
                    
                    # Handle actual response content from generated client
                    content = response.answer  # Generated client returns .answer property
                    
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
                        
                except Exception as e:
                    st.error(f"Chat failed: {str(e)}")

def main():
    """Main application entry point"""
    # Render login sidebar
    is_logged_in = render_login_sidebar()
    
    # Only show chat if logged in
    if is_logged_in:
        render_chat_interface()
    else:
        # Show welcome page
        st.markdown("""
        # 🤖 AI Document Assistant
        
        Please login to access your intelligent document analysis workspace.
        
        ## Capabilities:
        - 📚 Upload and manage your document library
        - 🤖 AI-powered document analysis and Q&A
        - 🖼️ View relevant document pages with answers
        - 🗃️ Ask questions about your database
        - 🧠 Context-aware responses with citations
        
        **Login using the sidebar to get started!**
        """)

if __name__ == "__main__":
    main()
