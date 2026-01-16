"""
CV Parsing System - Flask Application
Main entry point for the application
"""
import os
from app import create_app

# Get API key from environment
API_KEY = os.getenv('GEMINI_API_KEY')

if __name__ == '__main__':
    app = create_app(API_KEY)
    app.run(debug=True, host='0.0.0.0', port=5000)
