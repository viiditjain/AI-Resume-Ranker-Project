#!/usr/bin/env python3
"""
Run script for AI-Powered Resume Ranker
This script provides an easy way to start the application
"""

import os
import sys
import subprocess

def check_dependencies():
    """Check if all required dependencies are installed."""
    try:
        import flask
        import spacy
        import sklearn
        import PyPDF2
        import pandas
        import numpy
        print("✅ All dependencies are installed")
        return True
    except ImportError as e:
        print(f"❌ Missing dependency: {e}")
        print("Please run: python setup.py")
        return False

def check_spacy_model():
    """Check if SpaCy model is downloaded."""
    try:
        import spacy
        nlp = spacy.load("en_core_web_sm")
        print("✅ SpaCy English model is available")
        return True
    except OSError:
        print("❌ SpaCy English model not found")
        print("Please run: python -m spacy download en_core_web_sm")
        return False

def create_directories():
    """Create necessary directories."""
    directories = ['uploads', 'results', 'templates']
    for directory in directories:
        if not os.path.exists(directory):
            os.makedirs(directory)
            print(f"✅ Created directory: {directory}")

def main():
    print("🚀 Starting AI-Powered Resume Ranker...")
    print("=" * 50)
    
    # Check Python version
    if sys.version_info < (3, 8):
        print("❌ Python 3.8 or higher is required")
        sys.exit(1)
    
    print(f"✅ Python {sys.version.split()[0]} detected")
    
    # Check dependencies
    if not check_dependencies():
        sys.exit(1)
    
    # Check SpaCy model
    if not check_spacy_model():
        sys.exit(1)
    
    # Create directories
    create_directories()
    
    print("\n🌐 Starting web server...")
    print("📱 Open your browser and go to: http://localhost:5001")
    print("🛑 Press Ctrl+C to stop the server")
    print("=" * 50)
    
    # Start the Flask application
    try:
        from app import app
        app.run(debug=True, host='0.0.0.0', port=5001)
    except KeyboardInterrupt:
        print("\n👋 Server stopped. Goodbye!")
    except Exception as e:
        print(f"❌ Error starting server: {e}")
        sys.exit(1)

if __name__ == "__main__":
    main()
