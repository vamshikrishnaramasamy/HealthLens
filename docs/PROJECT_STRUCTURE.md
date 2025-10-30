# Health Lens Project Structure

This document describes the organized folder structure of the Health Lens application.

## 📁 Root Directory Structure

```
HealthLens/
├── 📄 healthlens.py          # Main entry point script
├── 📄 run.py                # Production server runner
├── 📄 requirements.txt      # Python dependencies
├── 📄 .env                  # Environment variables
├── 📄 .gitignore           # Git ignore rules
├── 📄 README.md            # Project documentation
│
├── 📂 src/                  # Source code
│   ├── 📂 backend/         # Flask API server
│   └── 📂 frontend/        # React frontend
│
├── 📂 scripts/             # Development & utility scripts
│   ├── 📄 dev.py           # Development server
│   ├── 📄 setup.py         # Environment setup
│   ├── 📄 fix_adherence.py # Database maintenance
│   ├── 📄 migrate_db.py    # Database migration
│   ├── 📄 generate_cert.py # SSL certificate generation
│   ├── 📄 quickstart.sh    # Quick setup script
│   └── 📄 app_backup.py    # Legacy backup
│
├── 📂 tools/               # Development tools
│   └── 📄 verify_requirements.py # Dependency verification
│
├── 📂 tests/               # Test files
│   ├── 📄 test_*.py        # Test cases
│   └── 📄 TESTING_GUIDE.md # Testing documentation
│
├── 📂 docs/                # Documentation
│   ├── 📄 PROJECT_STRUCTURE.md # This file
│   └── 📂 examples/        # Example files
│       └── 📄 test_biometric.html
│
├── 📂 data/                # Database backups
├── 📂 instance/            # SQLite database files
├── 📂 logs/                # Application logs
├── 📂 certs/               # SSL certificates
└── 📂 venv/                # Python virtual environment
```

## 🚀 Quick Start Commands

### Using the main entry point:
```bash
# Set up development environment
python healthlens.py setup

# Run development server
python healthlens.py dev

# Run production server
python healthlens.py run

# Run tests
python healthlens.py test

# Verify installation
python healthlens.py verify

# Show help
python healthlens.py help
```

### Direct script execution:
```bash
# Development server
python scripts/dev.py

# Setup environment
python scripts/setup.py

# Verify requirements
python tools/verify_requirements.py

# Production server
python run.py
```

## 📂 Detailed Directory Descriptions

### `/src/backend/` - Flask API Server
Contains the main Flask application with modular structure:
- `app.py` - Flask app factory
- `models/` - Database models
- `routes/` - API endpoints
- `services/` - Business logic
- `utils/` - Helper functions

### `/src/frontend/` - React Frontend
Contains the React single-page application:
- `static/` - Static assets
- `templates/` - HTML templates

### `/scripts/` - Development Scripts
Utility scripts for development and maintenance:
- **dev.py** - Enhanced development server with helpful output
- **setup.py** - Automated environment setup
- **fix_adherence.py** - Database maintenance for adherence tracking
- **migrate_db.py** - Database migration utilities
- **generate_cert.py** - SSL certificate generation

### `/tools/` - Development Tools
Tools for development workflow:
- **verify_requirements.py** - Comprehensive dependency verification

### `/tests/` - Test Suite
Comprehensive test coverage:
- API endpoint tests
- Database model tests
- Integration tests
- Testing documentation

### `/docs/` - Documentation
Project documentation and examples:
- Architecture documentation
- API documentation
- Example files and demos

## 🔧 Configuration Files

- **requirements.txt** - Python package dependencies
- **.env** - Environment variables (create from template)
- **.gitignore** - Git ignore patterns
- **healthlens.py** - Main CLI interface

## 📊 Data Directories

- **data/** - Database backups and exports
- **instance/** - SQLite database files
- **logs/** - Application and server logs
- **certs/** - SSL certificates for HTTPS

## 🛠️ Development Workflow

1. **Initial Setup**: `python healthlens.py setup`
2. **Development**: `python healthlens.py dev`
3. **Testing**: `python healthlens.py test`
4. **Verification**: `python healthlens.py verify`
5. **Production**: `python healthlens.py run`

This organized structure makes the project more maintainable, scalable, and easier to navigate for both development and deployment.