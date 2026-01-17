#!/usr/bin/env python3
"""
Development server with enhanced features
"""

import sys
import os
import subprocess
from pathlib import Path

def main():
    """Run the development server with helpful output"""
    
    # Ensure we're in the project root (parent of scripts directory)
    project_root = Path(__file__).parent.parent
    os.chdir(project_root)
    
    # Check if virtual environment exists
    venv_path = project_root / 'venv'
    if not venv_path.exists():
        print("❌ Virtual environment not found!")
        print("💡 Run: python -m venv venv && source venv/bin/activate && pip install -r requirements.txt")
        return 1
    
    # Check if .env exists
    env_path = project_root / '.env'
    if not env_path.exists():
        print("⚠️  .env file not found - using default settings")
    
    print("🏥 Health Lens Development Server")
    print("=" * 50)
    print("📁 Project Structure:")
    print("   📂 src/backend/     - Flask API server")
    print("   📂 src/frontend/    - React SPA")
    print("   📂 tests/           - Test files")
    print("   📂 scripts/         - Utility scripts")
    print("   📂 instance/        - Database files")
    print("=" * 50)
    print("🚀 Starting server...")
    print("📱 Open http://localhost:5000 in your browser")
    print("🔧 Press Ctrl+C to stop")
    print("=" * 50)
    
    # Run the application
    try:
        # Add backend to Python path
        backend_path = project_root / 'src' / 'backend'
        sys.path.insert(0, str(backend_path))
        
        # Import and run
        from app import app
        app.run(
            host='0.0.0.0',
            port=5000,
            debug=True
        )
    except KeyboardInterrupt:
        print("\n👋 Server stopped")
        return 0
    except Exception as e:
        print(f"❌ Error starting server: {e}")
        return 1

if __name__ == '__main__':
    sys.exit(main())