#!/usr/bin/env python3
"""
Verify that all requirements in requirements.txt are properly installed
and that Health Lens can run successfully.
"""

import sys
import os

def test_imports():
    """Test all critical imports"""
    
    print("🧪 Testing Health Lens Dependencies")
    print("=" * 50)
    
    try:
        # Test Flask imports
        from flask import Flask, jsonify, request, Blueprint, current_app, send_from_directory
        from flask_cors import CORS
        from flask_sqlalchemy import SQLAlchemy
        print("✅ Flask framework imports OK")
        
        # Test JWT
        import jwt as pyjwt
        print("✅ JWT imports OK")
        
        # Test Werkzeug
        from werkzeug.security import generate_password_hash, check_password_hash
        print("✅ Werkzeug security imports OK")
        
        # Test AI
        import google.generativeai as genai
        print("✅ Google Generative AI imports OK")
        
        # Test PIL
        from PIL import Image
        print("✅ Pillow imports OK")
        
        # Test requests
        import requests
        print("✅ Requests imports OK")
        
        # Test built-ins
        import json, base64, io, os, sys, smtplib
        from email.mime.text import MIMEText
        from email.mime.multipart import MIMEMultipart
        from datetime import datetime, timezone, timedelta
        from functools import wraps
        print("✅ Built-in modules OK")
        
        # Test pytest
        import pytest
        print("✅ Pytest imports OK")
        
        # Test dotenv
        from dotenv import load_dotenv
        print("✅ Python-dotenv imports OK")
        
        return True
        
    except ImportError as e:
        print(f"❌ Import error: {e}")
        print("💡 Try running: pip install -r requirements.txt")
        return False

def test_app_creation():
    """Test that the Health Lens app can be created"""
    
    print("\n🏗️  Testing Health Lens App Creation")
    print("=" * 50)
    
    # Add backend to path (go up from tools/ to project root)
    project_root = os.path.dirname(os.path.dirname(__file__))
    backend_path = os.path.join(project_root, 'src', 'backend')
    sys.path.insert(0, backend_path)
    
    try:
        # Test app creation
        from app import create_app
        app = create_app()
        print("✅ App creation successful")
        
        # Test models import
        from models import db, User, Medication, FamilyMember
        print("✅ Database models import successful")
        
        # Test services import
        from services import EMAIL_ENABLED, GEMINI_ENABLED
        print("✅ Services import successful")
        
        # Test utils import
        from utils import token_required, generate_confirmation_token
        print("✅ Utils import successful")
        
        return True
        
    except Exception as e:
        print(f"❌ Error: {e}")
        return False

def main():
    """Main verification function"""
    
    print("🔍 Health Lens Requirements Verification")
    print("=" * 60)
    
    # Test imports
    imports_ok = test_imports()
    
    # Test app creation
    app_ok = test_app_creation()
    
    # Final result
    print("\n" + "=" * 60)
    if imports_ok and app_ok:
        print("🎉 All tests passed!")
        print("✅ Health Lens is ready to run")
        print("\n💡 To start the app:")
        print("   python3 dev.py")
        return 0
    else:
        print("❌ Some tests failed")
        print("💡 Check the errors above and install missing dependencies")
        return 1

if __name__ == "__main__":
    sys.exit(main())