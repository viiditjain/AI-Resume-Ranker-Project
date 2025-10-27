#!/usr/bin/env python3
"""
Setup script for AI-Powered Resume Ranker
This script helps set up the environment and install dependencies
"""

import subprocess
import sys
import os

def run_command(command, description):
    """Run a command and handle errors."""
    print(f"🔄 {description}...")
    try:
        result = subprocess.run(command, shell=True, check=True, capture_output=True, text=True)
        print(f"✅ {description} completed successfully")
        return True
    except subprocess.CalledProcessError as e:
        print(f"❌ Error in {description}: {e.stderr}")
        return False

def main():
    print("🚀 Setting up AI-Powered Resume Ranker...")
    print("=" * 50)
    
    # Check Python version
    if sys.version_info < (3, 8):
        print("❌ Python 3.8 or higher is required")
        sys.exit(1)
    
    print(f"✅ Python {sys.version.split()[0]} detected")
    
    # Install Python dependencies
    if not run_command("pip install -r requirements.txt", "Installing Python dependencies"):
        print("❌ Failed to install Python dependencies")
        sys.exit(1)
    
    # Download SpaCy model
    if not run_command("python -m spacy download en_core_web_sm", "Downloading SpaCy English model"):
        print("❌ Failed to download SpaCy model")
        sys.exit(1)
    
    # Create necessary directories
    directories = ['uploads', 'results', 'templates']
    for directory in directories:
        if not os.path.exists(directory):
            os.makedirs(directory)
            print(f"✅ Created directory: {directory}")
    
    print("\n🎉 Setup completed successfully!")
    print("\n📋 Next steps:")
    print("1. Run: python app.py")
    print("2. Open: http://localhost:5000")
    print("3. Upload resumes and job descriptions to get AI-powered rankings!")
    
    print("\n📚 Features:")
    print("• PDF, DOCX, and TXT resume support")
    print("• AI-powered similarity scoring")
    print("• Keyword matching analysis")
    print("• Experience and education scoring")
    print("• HR report generation")
    print("• Modern web interface")

if __name__ == "__main__":
    main()
