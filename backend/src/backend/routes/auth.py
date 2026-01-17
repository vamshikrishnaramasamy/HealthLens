from flask import Blueprint, request, jsonify, current_app
import jwt as pyjwt
from datetime import datetime, timedelta, timezone
from models import db, User
from utils import is_valid_email, token_required

auth_bp = Blueprint('auth', __name__)

@auth_bp.route('/register', methods=['POST'])
def register():
    """Register a new user"""
    data = request.get_json()
    
    if not data or not data.get('email') or not data.get('password') or not data.get('name'):
        return jsonify({'error': 'Name, email and password required'}), 400
    
    email = data['email'].lower().strip()
    
    if not is_valid_email(email):
        return jsonify({'error': 'Invalid email format'}), 400
    
    if User.query.filter_by(email=email).first():
        return jsonify({'error': 'Email already registered'}), 400
    
    try:
        user = User(
            email=email,
            name=data['name'].strip()
        )
        user.set_password(data['password'])
        
        db.session.add(user)
        db.session.commit()
        
        # Generate JWT token
        token = pyjwt.encode({
            'user_id': user.id,
            'exp': datetime.now(timezone.utc) + timedelta(days=30)
        }, current_app.config['SECRET_KEY'], algorithm='HS256')
        
        return jsonify({
            'token': token,
            'user': {
                'id': user.id,
                'name': user.name,
                'email': user.email
            }
        }), 201
        
    except Exception as e:
        db.session.rollback()
        return jsonify({'error': str(e)}), 500

@auth_bp.route('/login', methods=['POST'])
def login():
    """Login user"""
    data = request.get_json()
    
    if not data or not data.get('email') or not data.get('password'):
        return jsonify({'error': 'Email and password required'}), 400
    
    email = data['email'].lower().strip()
    user = User.query.filter_by(email=email).first()
    
    if not user or not user.check_password(data['password']):
        return jsonify({'error': 'Invalid credentials'}), 401
    
    try:
        # Generate JWT token
        token = pyjwt.encode({
            'user_id': user.id,
            'exp': datetime.now(timezone.utc) + timedelta(days=30)
        }, current_app.config['SECRET_KEY'], algorithm='HS256')
        
        return jsonify({
            'token': token,
            'user': {
                'id': user.id,
                'name': user.name,
                'email': user.email
            }
        })
        
    except Exception as e:
        return jsonify({'error': str(e)}), 500

@auth_bp.route('/google', methods=['POST'])
def google_signin():
    """Sign in with Google OAuth"""
    import requests
    
    data = request.get_json()
    
    # Get the ID token from the request
    id_token = data.get('id_token')
    
    if not id_token:
        # For demo/development: create a test Google user
        # In production, you should always require the id_token
        if data.get('platform') == 'ios':
            # Demo mode: Create or login a demo Google user
            demo_email = 'google.demo@healthlens.app'
            demo_name = 'Google Demo User'
            
            user = User.query.filter_by(email=demo_email).first()
            
            if not user:
                user = User(
                    email=demo_email,
                    name=demo_name,
                    google_id='demo_google_id'
                )
                # Set a random password since it won't be used
                import secrets
                user.set_password(secrets.token_hex(32))
                db.session.add(user)
                db.session.commit()
            
            token = pyjwt.encode({
                'user_id': user.id,
                'exp': datetime.now(timezone.utc) + timedelta(days=30)
            }, current_app.config['SECRET_KEY'], algorithm='HS256')
            
            return jsonify({
                'token': token,
                'user': {
                    'id': user.id,
                    'name': user.name,
                    'email': user.email
                }
            })
        
        return jsonify({'error': 'Google ID token required'}), 400
    
    try:
        # Verify the ID token with Google
        google_response = requests.get(
            f'https://oauth2.googleapis.com/tokeninfo?id_token={id_token}'
        )
        
        if google_response.status_code != 200:
            return jsonify({'error': 'Invalid Google token'}), 401
        
        google_data = google_response.json()
        
        # Verify the token is for our app (check aud claim matches your client ID)
        # In production, uncomment and set your CLIENT_ID:
        # GOOGLE_CLIENT_ID = current_app.config.get('GOOGLE_CLIENT_ID')
        # if google_data.get('aud') != GOOGLE_CLIENT_ID:
        #     return jsonify({'error': 'Token not issued for this application'}), 401
        
        google_id = google_data.get('sub')
        email = google_data.get('email')
        name = google_data.get('name', email.split('@')[0])
        
        if not email:
            return jsonify({'error': 'Email not provided by Google'}), 400
        
        # Find or create user
        user = User.query.filter_by(email=email).first()
        
        if user:
            # Update Google ID if not set
            if not user.google_id:
                user.google_id = google_id
                db.session.commit()
        else:
            # Create new user
            user = User(
                email=email,
                name=name,
                google_id=google_id
            )
            # Set a random password since they're using Google auth
            import secrets
            user.set_password(secrets.token_hex(32))
            db.session.add(user)
            db.session.commit()
        
        # Generate JWT token
        token = pyjwt.encode({
            'user_id': user.id,
            'exp': datetime.now(timezone.utc) + timedelta(days=30)
        }, current_app.config['SECRET_KEY'], algorithm='HS256')
        
        return jsonify({
            'token': token,
            'user': {
                'id': user.id,
                'name': user.name,
                'email': user.email
            }
        })
        
    except Exception as e:
        db.session.rollback()
        return jsonify({'error': str(e)}), 500

@auth_bp.route('/google/callback', methods=['POST'])
def google_callback():
    """Exchange Google authorization code for tokens and create/login user"""
    import requests
    import os
    
    data = request.get_json()
    code = data.get('code')
    
    if not code:
        return jsonify({'error': 'Authorization code required'}), 400
    
    # Get OAuth configuration from environment or config
    client_id = os.environ.get('GOOGLE_CLIENT_ID', current_app.config.get('GOOGLE_CLIENT_ID'))
    client_secret = os.environ.get('GOOGLE_CLIENT_SECRET', current_app.config.get('GOOGLE_CLIENT_SECRET'))
    redirect_uri = data.get('redirect_uri', 'com.healthlens.app:/oauth2callback')
    
    # Client ID is always required
    if not client_id:
        # Demo mode: if credentials aren't configured, use demo user
        demo_email = 'google.oauth@healthlens.app'
        demo_name = 'Google OAuth User'
        
        user = User.query.filter_by(email=demo_email).first()
        
        if not user:
            import secrets
            user = User(
                email=demo_email,
                name=demo_name,
                google_id='oauth_demo_id'
            )
            user.set_password(secrets.token_hex(32))
            db.session.add(user)
            db.session.commit()
        
        token = pyjwt.encode({
            'user_id': user.id,
            'exp': datetime.now(timezone.utc) + timedelta(days=30)
        }, current_app.config['SECRET_KEY'], algorithm='HS256')
        
        return jsonify({
            'token': token,
            'user': {
                'id': user.id,
                'name': user.name,
                'email': user.email
            }
        })
    
    try:
        # Exchange authorization code for tokens
        # For native apps (iOS), client_secret is NOT required/recommended
        token_data = {
            'code': code,
            'client_id': client_id,
            'redirect_uri': redirect_uri,
            'grant_type': 'authorization_code'
        }
        
        if client_secret:
            token_data['client_secret'] = client_secret
            
        token_response = requests.post(
            'https://oauth2.googleapis.com/token',
            data=token_data
        )
        
        if token_response.status_code != 200:
            error_data = token_response.json()
            return jsonify({'error': error_data.get('error_description', 'Token exchange failed')}), 400
        
        tokens = token_response.json()
        id_token = tokens.get('id_token')
        
        if not id_token:
            return jsonify({'error': 'No ID token received from Google'}), 400
        
        # Verify the ID token and get user info
        userinfo_response = requests.get(
            'https://oauth2.googleapis.com/tokeninfo',
            params={'id_token': id_token}
        )
        
        if userinfo_response.status_code != 200:
            return jsonify({'error': 'Failed to verify ID token'}), 400
        
        google_data = userinfo_response.json()
        
        google_id = google_data.get('sub')
        email = google_data.get('email')
        name = google_data.get('name', email.split('@')[0] if email else 'User')
        
        if not email:
            return jsonify({'error': 'Email not provided by Google'}), 400
        
        # Find or create user
        user = User.query.filter_by(email=email).first()
        
        if user:
            if not user.google_id:
                user.google_id = google_id
                db.session.commit()
        else:
            import secrets
            user = User(
                email=email,
                name=name,
                google_id=google_id
            )
            user.set_password(secrets.token_hex(32))
            db.session.add(user)
            db.session.commit()
        
        # Generate our JWT token
        token = pyjwt.encode({
            'user_id': user.id,
            'exp': datetime.now(timezone.utc) + timedelta(days=30)
        }, current_app.config['SECRET_KEY'], algorithm='HS256')
        
        return jsonify({
            'token': token,
            'user': {
                'id': user.id,
                'name': user.name,
                'email': user.email
            }
        })
        
    except Exception as e:
        db.session.rollback()
        return jsonify({'error': str(e)}), 500

@auth_bp.route('/profile', methods=['GET'])
@token_required
def get_profile(current_user):
    """Get user profile"""
    return jsonify({
        'id': current_user.id,
        'name': current_user.name,
        'email': current_user.email,
        'access_code': current_user.access_code,
        'access_code_expires': current_user.access_code_expires.isoformat() if current_user.access_code_expires else None,
        'created_at': current_user.created_at.isoformat()
    })

@auth_bp.route('/generate-access-code', methods=['POST'])
@token_required
def generate_access_code(current_user):
    """Generate a new access code for family member connections"""
    import random
    import string
    
    try:
        # Generate a 6-character alphanumeric code
        code = ''.join(random.choices(string.ascii_uppercase + string.digits, k=6))
        
        # Set expiration to 24 hours from now
        expires = datetime.now(timezone.utc) + timedelta(hours=24)
        
        current_user.access_code = code
        current_user.access_code_expires = expires
        
        db.session.commit()
        
        return jsonify({
            'access_code': code,
            'expires': expires.isoformat(),
            'message': 'Access code generated successfully'
        })
        
    except Exception as e:
        db.session.rollback()
        return jsonify({'error': str(e)}), 500

@auth_bp.route('/update-profile', methods=['PUT'])
@token_required
def update_profile(current_user):
    """Update user profile"""
    data = request.get_json()
    
    if not data:
        return jsonify({'error': 'No data provided'}), 400
    
    try:
        if 'name' in data:
            current_user.name = data['name'].strip()
        
        if 'email' in data:
            email = data['email'].lower().strip()
            if not is_valid_email(email):
                return jsonify({'error': 'Invalid email format'}), 400
            
            # Check if email is already taken by another user
            existing_user = User.query.filter_by(email=email).first()
            if existing_user and existing_user.id != current_user.id:
                return jsonify({'error': 'Email already taken'}), 400
            
            current_user.email = email
        
        db.session.commit()
        
        return jsonify({
            'user': {
                'id': current_user.id,
                'name': current_user.name,
                'email': current_user.email
            },
            'message': 'Profile updated successfully'
        })
        
    except Exception as e:
        db.session.rollback()
        return jsonify({'error': str(e)}), 500

@auth_bp.route('/change-password', methods=['PUT'])
@token_required
def change_password(current_user):
    """Change user password"""
    data = request.get_json()
    
    if not data or not data.get('current_password') or not data.get('new_password'):
        return jsonify({'error': 'Current password and new password required'}), 400
    
    if not current_user.check_password(data['current_password']):
        return jsonify({'error': 'Current password is incorrect'}), 400
    
    try:
        current_user.set_password(data['new_password'])
        db.session.commit()
        
        return jsonify({'message': 'Password changed successfully'})
        
    except Exception as e:
        db.session.rollback()
        return jsonify({'error': str(e)}), 500

@auth_bp.route('/delete-account', methods=['DELETE'])
@token_required
def delete_account(current_user):
    """Delete user account"""
    try:
        db.session.delete(current_user)
        db.session.commit()
        
        return jsonify({'message': 'Account deleted successfully'})
        
    except Exception as e:
        db.session.rollback()
        return jsonify({'error': str(e)}), 500

@auth_bp.route('/export-data', methods=['GET'])
@token_required
def export_data(current_user):
    """Export user data"""
    from models import Medication, FamilyMember
    
    try:
        # Get user's medications
        medications = Medication.query.filter_by(user_id=current_user.id).all()
        meds_data = []
        for med in medications:
            meds_data.append({
                'name': med.name,
                'dosage': med.dosage,
                'frequency': med.frequency,
                'instructions': med.instructions,
                'created_at': med.created_at.isoformat()
            })
        
        # Get family members
        family_members = FamilyMember.query.filter_by(user_id=current_user.id).all()
        family_data = []
        for member in family_members:
            family_data.append({
                'name': member.name,
                'relationship': member.relationship,
                'email': member.email,
                'created_at': member.created_at.isoformat()
            })
        
        export_data = {
            'user': {
                'name': current_user.name,
                'email': current_user.email,
                'created_at': current_user.created_at.isoformat()
            },
            'medications': meds_data,
            'family_members': family_data,
            'exported_at': datetime.now(timezone.utc).isoformat()
        }
        
        return jsonify(export_data)
        
    except Exception as e:
        return jsonify({'error': str(e)}), 500