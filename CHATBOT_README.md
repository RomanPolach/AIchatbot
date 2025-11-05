# 🤖 Document RAG Chatbot UI

A Streamlit-based web interface for your Document RAG system with login functionality.

## 🚀 Quick Start

### Option 1: Windows
```bash
run_chatbot.bat
```

### Option 2: Linux/Mac
```bash
chmod +x run_chatbot.sh
./run_chatbot.sh
```

### Option 3: Manual
```bash
pip install -r streamlit_requirements.txt
streamlit run chatbot_ui.py
```

The chatbot will open at: **http://localhost:8501**

## 🔐 Login

Use your existing API credentials:
- **Email**: Your registered email
- **Password**: Your account password

The login uses the same `/api/v1/auth/login` endpoint as your API.

## ✨ Features

### 🎯 Core Functionality
- **Document Search**: Ask questions about your uploaded documents
- **Page Images**: View relevant document pages automatically
- **Semantic Search**: AI finds relevant content using embeddings
- **Multimodal Responses**: See both text and images in answers

### 🎨 UI Features
- **Sidebar Login**: Clean, persistent login interface
- **Chat History**: Full conversation memory
- **Real-time Responses**: Streaming answers with typing indicators
- **Error Handling**: Graceful error messages and retry options
- **Responsive Design**: Works on desktop and mobile

### 🔒 Security
- **JWT Authentication**: Secure token-based login
- **Session Management**: Persistent login until logout
- **API Integration**: Connects to your existing FastAPI backend

## 📱 How to Use

1. **Login**: Enter your credentials in the sidebar
2. **Chat**: Type questions in the chat input
3. **View Results**: See text answers and relevant document pages
4. **Continue**: Keep chatting with full conversation context

## 🔧 Configuration

### API URL
Update the `API_BASE_URL` in `chatbot_ui.py` if needed:
```python
API_BASE_URL = "https://roman.azurewebsites.net"  # Your Azure app URL
```

### Customization
- **Theme**: Modify Streamlit config in `st.set_page_config()`
- **Styling**: Add custom CSS with `st.markdown()` with unsafe_allow_html
- **Features**: Extend with additional API endpoints

## 🛠️ Development

### File Structure
```
├── chatbot_ui.py           # Main Streamlit application
├── streamlit_requirements.txt  # Python dependencies
├── run_chatbot.sh          # Linux/Mac launcher
├── run_chatbot.bat         # Windows launcher
└── CHATBOT_README.md       # This file
```

### Key Functions
- `login()`: Authenticate with API
- `chat_with_agent()`: Send messages to RAG agent
- `render_login_sidebar()`: Handle login UI
- `render_chat_interface()`: Main chat interface

## 🚀 Deployment

### Streamlit Cloud (Easiest)
1. Push to GitHub
2. Connect to Streamlit Cloud
3. Set environment variables
4. Deploy automatically

### Docker
```dockerfile
FROM python:3.12
WORKDIR /app
COPY streamlit_requirements.txt .
RUN pip install -r streamlit_requirements.txt
COPY . .
EXPOSE 8501
CMD ["streamlit", "run", "chatbot_ui.py", "--server.port=8501", "--server.address=0.0.0.0"]
```

### Azure/AWS/GCP
Deploy as container with port 8501 exposed.

## 🔍 Troubleshooting

### Common Issues
- **Login fails**: Check API URL and credentials
- **No response**: Verify backend is running
- **Images not showing**: Check middleware configuration
- **Slow responses**: Monitor API performance

### Debug Mode
Enable debug logging:
```python
import logging
logging.basicConfig(level=logging.DEBUG)
```

## 🎯 Next Steps

### Potential Enhancements
- **Document Upload**: Add file upload interface
- **User Management**: Registration and profile pages
- **Chat History**: Save conversations to database
- **Export Features**: Download chat transcripts
- **Voice Input**: Speech-to-text integration
- **Themes**: Multiple UI themes
- **Analytics**: Usage tracking and insights

### Integration Ideas
- **Admin Panel**: Manage documents and users
- **API Docs**: Built-in API documentation
- **Notifications**: Real-time updates
- **Collaboration**: Multi-user chat rooms

## 📞 Support

If you encounter issues:
1. Check your API connection
2. Verify login credentials
3. Review browser console for errors
4. Test API endpoints directly

---

**Enjoy your Document RAG Chatbot!** 🎉
