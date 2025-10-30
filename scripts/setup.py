#!/usr/bin/env python3
"""
Setup script for Health Lens development environment
"""

import os
import sys
import subprocess
from pathlib import Path

def run_command(cmd, description):
    """Run a command and handle errors"""
    print(f"🔄 {description}...")
    try:
        result = subprocess.run(cmd, shell=True, check=True, capture_output=True, text=True)
        print(f"✅ {description} completed")
        return True
    except subprocess.CalledProcessError as e:
        print(f"❌ {description} failed: {e.stderr}")
        return False

def main():
    """Setup the development environment"""
    
    project_root = Path(__file__).parent.parent
    os.chdir(project_root)
    
    print("🏥 Health Lens Setup")
    print("=" * 50)
    
    # Check Python version
    if sys.version_info < (3, 8):
        print("❌ Python 3.8+ required")
        return 1
    
    print(f"✅ Python {sys.version_info.major}.{sys.version_info.minor} detected")
    
    # Create virtual environment
    venv_path = project_root / 'venv'
    if not venv_path.exists():
        if not run_command("python -m venv venv", "Creating virtual environment"):
            return 1
    else:
        print("✅ Virtual environment already exists")
    
    # Activate and install requirements
    if os.name == 'nt':  # Windows
        activate_cmd = "venv\\Scripts\\activate"
        pip_cmd = "venv\\Scripts\\pip"
    else:  # Unix/Linux/macOS
        activate_cmd = "source venv/bin/activate"
        pip_cmd = "venv/bin/pip"
    
    # Install requirements
    if not run_command(f"{pip_cmd} install -r requirements.txt", "Installing dependencies"):
        return 1
    
    # Create necessary directories
    directories = ['instance', 'data', 'docs']
    for directory in directories:
        dir_path = project_root / directory
        if not dir_path.exists():
            dir_path.mkdir()
            print(f"✅ Created {directory}/ directory")
    
    # Check .env file
    env_path = project_root / '.env'
    if not env_path.exists():
        print("⚠️  .env file not found")
        print("💡 Create .env file with your configuration:")
        print("   SMTP_EMAIL=your-email@gmail.com")
        print("   SMTP_PASSWORD=your-app-password")
        print("   GEMINI_API_KEY=your-gemini-api-key")
    else:
        print("✅ .env file found")
    
    print("\n" + "=" * 50)
    print("🎉 Setup completed!")
    print("🚀 Run the app with: python dev.py")
    print("🧪 Run tests with: cd tests && python test_dose_tracking.py")
    print("📚 Check README.md for more information")
    print("=" * 50)
    
    return 0

if __name__ == '__main__':
    sys.exit(main())