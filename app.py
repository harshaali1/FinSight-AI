"""
FinSight AI - Deployment Entry Point

This file serves as the main entry point for Hugging Face Spaces deployment.
It simply imports and executes the main Streamlit frontend.

For Hugging Face Spaces, specify this as 'app_file: app.py' in README metadata.
"""

import sys
import os

# Add project root to Python path
sys.path.insert(0, os.path.dirname(__file__))

# Import and run the main frontend
# Hugging Face Spaces automatically runs this with Streamlit
exec(open("app/frontend_recommendation.py").read())
