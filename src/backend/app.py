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
    
    # Configuration
    app.config['SECRET_KEY'] = 'your-secret-key-change-in-production'
    
    # Set database path to instance directory
    project_root = os.path.dirname(os.path.dirname(os.path.dirname(__file__)))
    db_path = os.path.join(project_root, 'instance', 'healthlens.db')
    app.config['SQLALCHEMY_DATABASE_URI'] = f'sqlite:///{db_path}'
    app.config['SQLALCHEMY_TRACK_MODIFICATIONS'] = False
    
    # Initialize extensions
    CORS(app)
    db.init_app(app)
    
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
    @app.route('/')
    def serve_index():
        frontend_templates = os.path.join(os.path.dirname(os.path.dirname(__file__)), 'frontend', 'templates')
        return send_from_directory(frontend_templates, 'index.html')
    
    @app.route('/manifest.json')
    def serve_manifest():
        frontend_static = os.path.join(os.path.dirname(os.path.dirname(__file__)), 'frontend', 'static')
        return send_from_directory(frontend_static, 'manifest.json')
    
    @app.route('/favicon.ico')
    def favicon():
        """Serve favicon - prevents 404 error"""
        return '', 204  # No content
    
    # Create database tables
    with app.app_context():
        db.create_all()
        print("✓ Database tables created")
        
        # Start the medication scheduler
        if EMAIL_ENABLED:
            start_medication_scheduler(app)
            print("✓ Medication scheduler started")
            
            # Register cleanup function
            atexit.register(stop_medication_scheduler)
        else:
            print("⚠ Medication scheduler disabled (email not configured)")
    
    return app

# Create the app instance
app = create_app()

if __name__ == '__main__':
    print("\n" + "="*50)
    print("🏥 Health Lens - AI Medication Management")
    print("="*50)
    print(f"📧 Email Service: {'✓ Enabled' if EMAIL_ENABLED else '✗ Disabled (set SMTP_EMAIL)'}")
    print(f"🤖 AI Service: {'✓ Enabled' if GEMINI_ENABLED else '✗ Demo Mode (set GEMINI_API_KEY)'}")
    print("="*50)
    print("🚀 Starting server...")
    print("📱 Open http://localhost:5000 in your browser")
    print("="*50)
    
    # Run the app
    app.run(
        host='0.0.0.0',
        port=5000,
        debug=True
    )