from .auth import auth_bp
from .medications import medications_bp
from .scanner import scanner_bp
from .stats import stats_bp
from .family import family_bp
from .sharing import sharing_bp
from .emergency import emergency_bp

def register_blueprints(app):
    """Register all blueprints with the Flask app"""
    app.register_blueprint(auth_bp, url_prefix='/api/auth')
    app.register_blueprint(medications_bp, url_prefix='/api/medications')
    app.register_blueprint(scanner_bp, url_prefix='/api/scan')
    app.register_blueprint(stats_bp, url_prefix='/api/stats')
    app.register_blueprint(family_bp, url_prefix='/api/family')
    app.register_blueprint(sharing_bp, url_prefix='/api/sharing')
    app.register_blueprint(emergency_bp, url_prefix='/api/emergency')

__all__ = [
    'auth_bp', 'medications_bp', 'scanner_bp', 'stats_bp', 'family_bp', 'sharing_bp', 'emergency_bp',
    'register_blueprints'
]