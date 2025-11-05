#!/bin/bash

# Install Streamlit requirements
pip install -r streamlit_requirements.txt

# Run Streamlit app
streamlit run chatbot_ui.py --server.port 8501 --server.address 0.0.0.0
