from flask import Flask, jsonify, send_from_directory
from flask_cors import CORS
from datetime import datetime, timezone
import os
import sys
import atexit
from dotenv import load_dotenv

# Load environment variables from .env file
load_dotenv()

# Add the backend directory to Python path
sys.path.append(os.path.dirname(os.path.abspath(__file__)))

# Import our modular components
from models import db
from routes import register_blueprints
from services import EMAIL_ENABLED, GEMINI_ENABLED
from services.scheduler import start_medication_scheduler, stop_medication_scheduler

def create_app():
    """Application factory pattern"""
    app = Flask(__name__)
    
    # Configuration from environment
    app.config['SECRET_KEY'] = os.environ.get('SECRET_KEY', 'dev-secret-key-change-in-production')
    
    # Database configuration
    # Production: Use DATABASE_URL (PostgreSQL from Railway/Heroku)
    # Development: Use SQLite locally
    database_url = os.environ.get('DATABASE_URL')
    
    if database_url:
        # Railway uses postgres:// but SQLAlchemy needs postgresql://
        if database_url.startswith('postgres://'):
            database_url = database_url.replace('postgres://', 'postgresql://', 1)
        app.config['SQLALCHEMY_DATABASE_URI'] = database_url
        print(f"[OK] Using PostgreSQL database")
    else:
        # Local development - use SQLite
        backend_root = os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
        db_path = os.path.join(backend_root, 'instance', 'healthlens.db')
        app.config['SQLALCHEMY_DATABASE_URI'] = f'sqlite:///{db_path}'
        print(f"[OK] Using SQLite database (local development)")
    
    app.config['SQLALCHEMY_TRACK_MODIFICATIONS'] = False
    
    # Google OAuth config
    app.config['GOOGLE_CLIENT_ID'] = os.environ.get('GOOGLE_CLIENT_ID')
    
    # Initialize extensions
    CORS(app)
    db.init_app(app)
    
    # Project root for serving static files
    backend_root = os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
    project_root = os.path.dirname(backend_root)
    
    # Register blueprints
    register_blueprints(app)
    
    # Health check endpoint
    @app.route('/api/health', methods=['GET'])
    def health_check():
        """Health check endpoint"""
        return jsonify({
            'status': 'healthy',
            'timestamp': datetime.now(timezone.utc).isoformat(),
            'services': {
                'database': 'connected',
                'email': 'enabled' if EMAIL_ENABLED else 'disabled',
                'ai': 'enabled' if GEMINI_ENABLED else 'demo_mode'
            }
        })
    
    # Serve static files
    # Serve static files from React build (webapp/dist)
    @app.route('/', defaults={'path': ''})
    @app.route('/<path:path>')
    def serve_react_app(path):
        # Do not handle API routes - let them return 404 if not found
        if path.startswith('api/'):
            return jsonify({'error': 'API endpoint not found'}), 404

        dist_dir = os.path.join(project_root, 'webapp', 'dist')
        
        # If the path exists in the dist directory, serve it (e.g. assets/...)
        if path and os.path.exists(os.path.join(dist_dir, path)):
            return send_from_directory(dist_dir, path)
            
        # Otherwise, for SPA routes (login, dashboard, etc.), serve index.html
        return send_from_directory(dist_dir, 'index.html')

    
    # Create database tables
    with app.app_context():
        db.create_all()
        print("[OK] Database tables created")
        
        # Start the medication scheduler
        if EMAIL_ENABLED:
            start_medication_scheduler(app)
            print("[OK] Medication scheduler started")
            
            # Register cleanup function
            atexit.register(stop_medication_scheduler)
        else:
            print("[!] Medication scheduler disabled (email not configured)")
    
    return app

# Create the app instance
app = create_app()

if __name__ == '__main__':
    print("\n" + "="*50)
    print("[*] Health Lens - AI Medication Management")
    print("="*50)
    print(f"[*] Email Service: {'[OK] Enabled' if EMAIL_ENABLED else '[X] Disabled (set SMTP_EMAIL)'}")
    print(f"[*] AI Service: {'[OK] Enabled' if GEMINI_ENABLED else '[X] Demo Mode (set GEMINI_API_KEY)'}")
    print("="*50)
    print("[*] Starting server...")
    print("[*] Open http://localhost:5001 in your browser")
    print("="*50)
    
    # Run the app
    app.run(
        host='0.0.0.0',
        port=5001,
        debug=True
    )