#!/bin/bash

# MediTrack Quick Start Script
# Automates setup for development environment

echo "🏥 MediTrack Quick Start Setup"
echo "================================"
echo ""

# Colors for output
RED='\033[0;31m'
GREEN='\033[0;32m'
YELLOW='\033[1;33m'
NC='\033[0m' # No Color

# Check if Python is installed
if ! command -v python3 &> /dev/null; then
    echo -e "${RED}❌ Python 3 is not installed. Please install Python 3.8 or higher.${NC}"
    exit 1
fi

echo -e "${GREEN}✅ Python 3 detected${NC}"

# Check if Node.js is installed
if ! command -v node &> /dev/null; then
    echo -e "${RED}❌ Node.js is not installed. Please install Node.js 16 or higher.${NC}"
    exit 1
fi

echo -e "${GREEN}✅ Node.js detected${NC}"
echo ""

# Setup backend
echo "📦 Setting up backend..."

# Create virtual environment
if [ ! -d "venv" ]; then
    echo "Creating virtual environment..."
    python3 -m venv venv
fi

# Activate virtual environment
source venv/bin/activate 2>/dev/null || source venv/Scripts/activate 2>/dev/null

# Install Python dependencies
echo "Installing Python dependencies..."
pip install -q --upgrade pip
pip install -q -r requirements.txt

# Check if .env already exists and has secret keys
if [ -f ".env" ]; then
    if grep -q "your-secret-key-change-this-in-production" .env || grep -q "your-jwt-secret-key-change-this" .env; then
        echo "Updating .env with secure keys..."
        SECRET_KEY=$(python3 -c "import secrets; print(secrets.token_hex(32))")
        JWT_SECRET=$(python3 -c "import secrets; print(secrets.token_hex(32))")
        
        sed -i.bak "s/your-secret-key-change-this-in-production/$SECRET_KEY/" .env
        sed -i.bak "s/your-jwt-secret-key-change-this/$JWT_SECRET/" .env
        rm -f .env.bak
        
        echo -e "${GREEN}✅ Secure keys generated${NC}"
    else
        echo -e "${YELLOW}⚠️  .env already configured${NC}"
    fi
else
    echo -e "${RED}❌ .env file not found! Please create it first.${NC}"
    exit 1
fi

# Initialize database
echo "Initializing database..."
python3 -c "from app import app, db; app.app_context().push(); db.create_all()" 2>/dev/null

# Initialize with sample data
curl -s -X POST http://localhost:5000/api/init-db > /dev/null 2>&1 || echo "Database will be initialized on first run"

echo -e "${GREEN}✅ Database ready${NC}"

echo ""
echo "================================"
echo -e "${GREEN}✅ Setup Complete!${NC}"
echo ""
echo "To start the application:"
echo ""
echo "Terminal 1 (Backend):"
echo "  source venv/bin/activate  # or 'venv\\Scripts\\activate' on Windows"
echo "  python app.py"
echo ""
echo "Terminal 2 (Frontend - in browser):"
echo "  Open index.html or serve the frontend.js file"
echo ""
echo "The backend API will be available at:"
echo "  http://localhost:5000"
echo ""
echo "🎯 Good luck with your Congressional App Challenge!"
echo ""