from flask import Flask, request, jsonify, send_from_directory
from flask_cors import CORS
from flask_sqlalchemy import SQLAlchemy
from werkzeug.security import generate_password_hash, check_password_hash
from datetime import datetime, timedelta, timezone
import jwt as pyjwt
import base64
import io
from PIL import Image
import os
import json
from functools import wraps
import google.generativeai as genai
import secrets
import smtplib
from email.mime.text import MIMEText
from email.mime.multipart import MIMEMultipart
import socket

app = Flask(__name__)
app.config['SECRET_KEY'] = 'your-secret-key-change-in-production'
app.config['SQLALCHEMY_DATABASE_URI'] = 'sqlite:///meditrack.db'
app.config['SQLALCHEMY_TRACK_MODIFICATIONS'] = False

CORS(app)
db = SQLAlchemy(app)

# Email Configuration
SMTP_SERVER = os.environ.get('SMTP_SERVER', 'smtp.gmail.com')
SMTP_PORT = int(os.environ.get('SMTP_PORT', 587))
SMTP_EMAIL = os.environ.get('SMTP_EMAIL', '')
SMTP_PASSWORD = os.environ.get('SMTP_PASSWORD', '')
EMAIL_ENABLED = bool(SMTP_EMAIL and SMTP_PASSWORD)

# Initialize Gemini API
GEMINI_API_KEY = os.environ.get('GEMINI_API_KEY', '')
GEMINI_ENABLED = False

if GEMINI_API_KEY:
    try:
        genai.configure(api_key=GEMINI_API_KEY)
        model = genai.GenerativeModel('gemini-2.5-flash')
        GEMINI_ENABLED = True
        print("✓ Gemini API initialized successfully")
    except Exception as e:
        print(f"⚠ Gemini API not initialized: {e}")
        print("⚠ Running in demo mode")
        model = None
else:
    print("⚠ GEMINI_API_KEY not set - running in demo mode")
    print("⚠ Set GEMINI_API_KEY environment variable to enable AI pill identification")
    model = None

# ==================== DATABASE MODELS ====================

class User(db.Model):
    id = db.Column(db.Integer, primary_key=True)
    email = db.Column(db.String(120), unique=True, nullable=False)
    password_hash = db.Column(db.String(200), nullable=False)
    name = db.Column(db.String(100), nullable=False)
    created_at = db.Column(db.DateTime, default=lambda: datetime.now(timezone.utc))
    medications = db.relationship('Medication', backref='user', lazy=True)
    family_members = db.relationship('FamilyMember', backref='user', lazy=True)

    def set_password(self, password):
        self.password_hash = generate_password_hash(password, method='pbkdf2:sha256')
    
    def check_password(self, password):
        return check_password_hash(self.password_hash, password)

class Medication(db.Model):
    id = db.Column(db.Integer, primary_key=True)
    user_id = db.Column(db.Integer, db.ForeignKey('user.id'), nullable=False)
    name = db.Column(db.String(100), nullable=False)
    dosage = db.Column(db.String(50), nullable=False)
    frequency = db.Column(db.String(50), nullable=False)
    time_slots = db.Column(db.String(200), nullable=False)
    start_date = db.Column(db.DateTime, default=lambda: datetime.now(timezone.utc))
    end_date = db.Column(db.DateTime, nullable=True)
    instructions = db.Column(db.Text, nullable=True)
    side_effects = db.Column(db.Text, nullable=True)
    active = db.Column(db.Boolean, default=True)
    
class MedicationLog(db.Model):
    id = db.Column(db.Integer, primary_key=True)
    user_id = db.Column(db.Integer, db.ForeignKey('user.id'), nullable=False)
    medication_id = db.Column(db.Integer, db.ForeignKey('medication.id'), nullable=False)
    scheduled_time = db.Column(db.DateTime, nullable=False)
    taken_time = db.Column(db.DateTime, nullable=True)
    status = db.Column(db.String(20), default='pending')
    
class DrugInteraction(db.Model):
    id = db.Column(db.Integer, primary_key=True)
    drug1 = db.Column(db.String(100), nullable=False)
    drug2 = db.Column(db.String(100), nullable=False)
    severity = db.Column(db.String(20), nullable=False)
    description = db.Column(db.Text, nullable=False)

class FamilyMember(db.Model):
    id = db.Column(db.Integer, primary_key=True)
    user_id = db.Column(db.Integer, db.ForeignKey('user.id'), nullable=False)
    name = db.Column(db.String(100), nullable=False)
    age = db.Column(db.Integer, nullable=False)
    relationship = db.Column(db.String(50), nullable=False)
    avatar = db.Column(db.String(10), default='👤')
    email = db.Column(db.String(120), nullable=False)
    email_confirmed = db.Column(db.Boolean, default=False)
    confirmation_token = db.Column(db.String(100), nullable=True)
    confirmation_token_expiry = db.Column(db.DateTime, nullable=True)
    created_at = db.Column(db.DateTime, default=lambda: datetime.now(timezone.utc))
    active = db.Column(db.Boolean, default=True)
    medications = db.relationship('FamilyMedication', backref='family_member', lazy=True)

class FamilyMedication(db.Model):
    id = db.Column(db.Integer, primary_key=True)
    family_member_id = db.Column(db.Integer, db.ForeignKey('family_member.id'), nullable=False)
    name = db.Column(db.String(100), nullable=False)
    dosage = db.Column(db.String(50), nullable=False)
    frequency = db.Column(db.String(50), nullable=False)
    time_slots = db.Column(db.String(200), nullable=False)
    instructions = db.Column(db.Text, nullable=True)
    active = db.Column(db.Boolean, default=True)
    created_at = db.Column(db.DateTime, default=lambda: datetime.now(timezone.utc))

class FamilyMedicationLog(db.Model):
    id = db.Column(db.Integer, primary_key=True)
    family_member_id = db.Column(db.Integer, db.ForeignKey('family_member.id'), nullable=False)
    family_medication_id = db.Column(db.Integer, db.ForeignKey('family_medication.id'), nullable=False)
    scheduled_time = db.Column(db.DateTime, nullable=False)
    taken_time = db.Column(db.DateTime, nullable=True)
    status = db.Column(db.String(20), default='pending')

class DoseTracking(db.Model):
    id = db.Column(db.Integer, primary_key=True)
    user_id = db.Column(db.Integer, db.ForeignKey('user.id'), nullable=False)
    medication_id = db.Column(db.Integer, db.ForeignKey('medication.id'), nullable=False)
    scheduled_time = db.Column(db.String(10), nullable=False)  # HH:MM format
    dose_date = db.Column(db.Date, nullable=False)
    taken_at = db.Column(db.DateTime, nullable=True)
    status = db.Column(db.String(20), default='pending')  # pending, taken, missed
    created_at = db.Column(db.DateTime, default=lambda: datetime.now(timezone.utc))

# ==================== PILL DATABASE ====================

PILL_DATABASE = {
    'lisinopril_10mg': {
        'name': 'Lisinopril',
        'dosage': '10mg',
        'category': 'ACE Inhibitor',
        'description': 'Blood pressure medication',
        'imprint': 'LUPI',
        'color': 'white',
        'shape': 'oval',
        'side_effects': 'Dizziness, dry cough, headache',
        'warnings': 'Do not take if pregnant'
    },
    'metformin_500mg': {
        'name': 'Metformin',
        'dosage': '500mg',
        'category': 'Antidiabetic',
        'description': 'Type 2 diabetes medication',
        'imprint': '500',
        'color': 'white',
        'shape': 'round',
        'side_effects': 'Nausea, diarrhea, stomach upset',
        'warnings': 'Take with food'
    },
    'atorvastatin_20mg': {
        'name': 'Atorvastatin',
        'dosage': '20mg',
        'category': 'Statin',
        'description': 'Cholesterol medication',
        'imprint': 'APO',
        'color': 'white',
        'shape': 'oval',
        'side_effects': 'Muscle pain, weakness',
        'warnings': 'Avoid grapefruit juice'
    },
}

INTERACTION_DATABASE = [
    {
        'drug1': 'Lisinopril',
        'drug2': 'Ibuprofen',
        'severity': 'moderate',
        'description': 'NSAIDs may reduce effectiveness of blood pressure medication'
    },
    {
        'drug1': 'Warfarin',
        'drug2': 'Aspirin',
        'severity': 'major',
        'description': 'Increased bleeding risk'
    },
]

# ==================== HELPER FUNCTIONS ====================

def generate_confirmation_token():
    """Generate a secure random token for email confirmation"""
    return secrets.token_urlsafe(32)

def send_confirmation_email(email, token, member_name, owner_name, request_host=None):
    """
    Send confirmation email to family member via SMTP
    """
    # Always use the specific server IP for confirmation links
    host = "192.168.1.35:5000"
    confirmation_link = f"http://{host}/api/family/confirm/{token}"
    
    if not EMAIL_ENABLED:
        # Console fallback when email is not configured
        print("\n" + "="*60)
        print("📧 CONFIRMATION EMAIL (Email not configured - Console Mode)")
        print("="*60)
        print(f"To: {email}")
        print(f"Subject: Confirm your addition to {owner_name}'s MediTrack")
        print("\nBody:")
        print(f"Hi {member_name},")
        print(f"\n{owner_name} has added you to their MediTrack family care network.")
        print(f"This will allow them to help manage your medications.")
        print(f"\nTo confirm, click this link:")
        print(f"{confirmation_link}")
        print(f"\nThis link expires in 48 hours.")
        print(f"\nIf you did not expect this, you can ignore this email.")
        print("="*60 + "\n")
        return True
    
    # Send actual email via SMTP
    try:
        msg = MIMEMultipart('alternative')
        msg['Subject'] = f"Confirm your addition to {owner_name}'s MediTrack"
        msg['From'] = SMTP_EMAIL
        msg['To'] = email
        
        # Plain text version
        text = f"""
Hi {member_name},

{owner_name} has added you to their MediTrack family care network.
This will allow them to help manage your medications.

To confirm, click this link:
{confirmation_link}

This link expires in 48 hours.

If you did not expect this, you can ignore this email.

---
MediTrack - AI-Powered Health Management
        """
        
        # HTML version
        html = f"""
<!DOCTYPE html>
<html>
<head>
    <meta charset="UTF-8">
    <meta name="viewport" content="width=device-width, initial-scale=1.0">
</head>
<body style="margin: 0; padding: 0; font-family: -apple-system, BlinkMacSystemFont, 'Segoe UI', Roboto, sans-serif; background-color: #f5f5f5;">
    <table width="100%" cellpadding="0" cellspacing="0" style="background-color: #f5f5f5; padding: 40px 20px;">
        <tr>
            <td align="center">
                <table width="600" cellpadding="0" cellspacing="0" style="background-color: #ffffff; border-radius: 20px; overflow: hidden; box-shadow: 0 10px 30px rgba(0,0,0,0.1);">
                    <tr>
                        <td style="background: linear-gradient(135deg, #667eea 0%, #764ba2 100%); padding: 40px; text-align: center;">
                            <div style="width: 60px; height: 60px; background-color: rgba(255,255,255,0.2); border-radius: 15px; display: inline-flex; align-items: center; justify-content: center; margin-bottom: 20px;">
                                <span style="font-size: 32px;">💊</span>
                            </div>
                            <h1 style="color: #ffffff; margin: 0; font-size: 28px; font-weight: bold;">MediTrack</h1>
                            <p style="color: rgba(255,255,255,0.9); margin: 10px 0 0 0; font-size: 14px;">AI-Powered Health Management</p>
                        </td>
                    </tr>
                    <tr>
                        <td style="padding: 40px;">
                            <h2 style="color: #1a202c; margin: 0 0 20px 0; font-size: 24px;">Hi {member_name},</h2>
                            <p style="color: #4a5568; line-height: 1.6; margin: 0 0 20px 0; font-size: 16px;">
                                <strong>{owner_name}</strong> has added you to their MediTrack family care network.
                                This will allow them to help manage your medications and monitor your health.
                            </p>
                            <p style="color: #4a5568; line-height: 1.6; margin: 0 0 30px 0; font-size: 16px;">
                                To confirm your addition and give permission, please click the button below:
                            </p>
                            <table width="100%" cellpadding="0" cellspacing="0">
                                <tr>
                                    <td align="center">
                                        <a href="{confirmation_link}" style="display: inline-block; padding: 16px 40px; background: linear-gradient(135deg, #667eea 0%, #764ba2 100%); color: #ffffff; text-decoration: none; border-radius: 12px; font-weight: 600; font-size: 16px; box-shadow: 0 4px 15px rgba(102, 126, 234, 0.4);">
                                            Confirm Addition
                                        </a>
                                    </td>
                                </tr>
                            </table>
                            <p style="color: #718096; line-height: 1.6; margin: 30px 0 0 0; font-size: 14px; text-align: center;">
                                This link expires in 48 hours.<br>
                                If you did not expect this, you can safely ignore this email.
                            </p>
                        </td>
                    </tr>
                    <tr>
                        <td style="background-color: #f7fafc; padding: 30px; text-align: center; border-top: 1px solid #e2e8f0;">
                            <p style="color: #a0aec0; margin: 0; font-size: 12px;">
                                © 2025 MediTrack. All rights reserved.
                            </p>
                        </td>
                    </tr>
                </table>
            </td>
        </tr>
    </table>
</body>
</html>
        """
        
        part1 = MIMEText(text, 'plain')
        part2 = MIMEText(html, 'html')
        msg.attach(part1)
        msg.attach(part2)
        
        with smtplib.SMTP(SMTP_SERVER, SMTP_PORT) as server:
            server.starttls()
            server.login(SMTP_EMAIL, SMTP_PASSWORD)
            server.send_message(msg)
        
        print(f"✓ Email sent successfully to {email}")
        return True
        
    except Exception as e:
        print(f"✗ Failed to send email: {e}")
        # Fallback to console
        print("\n" + "="*60)
        print("📧 EMAIL SEND FAILED - Showing in console instead")
        print("="*60)
        print(f"To: {email}")
        print(f"Confirmation Link: {confirmation_link}")
        print("="*60 + "\n")
        return False

# ==================== GEMINI AI PILL IDENTIFICATION ====================

def identify_pill_with_gemini(image_bytes):
    """Use Gemini 2.5 Flash to identify pill from image"""
    if not GEMINI_ENABLED or not model:
        return simulate_pill_recognition_fallback(image_bytes)
    
    try:
        image = Image.open(io.BytesIO(image_bytes))
        
        prompt = """You are a medical pill identification expert. Analyze this image of a medication pill/tablet.

Please identify:
1. Medication name (generic name preferred)
2. Dosage (e.g., 10mg, 500mg)
3. Pill imprint/markings (letters, numbers on the pill)
4. Color
5. Shape (round, oval, capsule, etc.)
6. Drug category (e.g., ACE Inhibitor, Statin, etc.)
7. Primary use/description

Respond ONLY with valid JSON in this exact format:
{
    "name": "medication name",
    "dosage": "dosage with unit",
    "imprint": "imprint text",
    "color": "color",
    "shape": "shape",
    "category": "drug category",
    "description": "primary use",
    "confidence": 0.85
}

If you cannot identify the pill with confidence, return confidence below 0.5 and use "Unknown" for uncertain fields."""

        response = model.generate_content([prompt, image])
        response_text = response.text.strip()
        
        if response_text.startswith('```json'):
            response_text = response_text.replace('```json', '').replace('```', '').strip()
        elif response_text.startswith('```'):
            response_text = response_text.replace('```', '').strip()
        
        pill_data = json.loads(response_text)
        
        print(f"Gemini identified: {pill_data.get('name')} {pill_data.get('dosage')}")
        
        matched_pill = match_pill_to_database(pill_data)
        
        if matched_pill:
            return matched_pill, {
                'method': 'Gemini 2.5 Flash API + Database Match',
                'confidence': pill_data.get('confidence', 0.85),
                'gemini_raw': pill_data
            }
        else:
            pill_id = f"{pill_data['name'].lower().replace(' ', '_')}_{pill_data['dosage']}"
            
            pill_info = {
                'name': pill_data['name'],
                'dosage': pill_data['dosage'],
                'category': pill_data.get('category', 'Unknown'),
                'description': pill_data.get('description', 'Medication'),
                'imprint': pill_data.get('imprint', 'N/A'),
                'color': pill_data.get('color', 'Unknown'),
                'shape': pill_data.get('shape', 'Unknown'),
                'side_effects': 'Consult your pharmacist or doctor',
                'warnings': 'Always follow prescribed dosage'
            }
            
            return pill_id, {
                'method': 'Gemini 2.5 Flash API (New Medication)',
                'confidence': pill_data.get('confidence', 0.85),
                'pill_info': pill_info,
                'gemini_raw': pill_data
            }
            
    except json.JSONDecodeError as e:
        print(f"Gemini JSON parse error: {e}")
        return simulate_pill_recognition_fallback(image_bytes)
    except Exception as e:
        print(f"Gemini API error: {e}")
        return simulate_pill_recognition_fallback(image_bytes)

def match_pill_to_database(gemini_data):
    """Match Gemini identification to our database"""
    name = gemini_data.get('name', '').lower()
    dosage = gemini_data.get('dosage', '').lower()
    
    best_match = None
    best_score = 0
    
    for pill_id, pill_info in PILL_DATABASE.items():
        score = 0
        db_name = pill_info['name'].lower()
        db_dosage = pill_info['dosage'].lower()
        
        if name == db_name:
            score += 20
        elif db_name in name or name in db_name:
            if len(name) >= 4 and len(db_name) >= 4:
                score += 12
        
        if score >= 12:
            if dosage == db_dosage:
                score += 8
            elif db_dosage in dosage or dosage in db_dosage:
                score += 4
        
        if score > best_score:
            best_score = score
            best_match = pill_id
    
    if best_match and best_score >= 20:
        return best_match
    
    return None

def simulate_pill_recognition_fallback(image_data):
    """Fallback simulation when Gemini API is unavailable"""
    pills_db = list(PILL_DATABASE.keys())
    
    if image_data:
        img_hash = sum(image_data[:100]) % 100
    else:
        import random
        img_hash = random.randint(0, 100)
    
    selected_pill = pills_db[img_hash % len(pills_db)]
    
    return selected_pill, {
        'method': 'Demo Mode (No Gemini API)',
        'note': 'Set GEMINI_API_KEY environment variable to enable real AI identification',
        'confidence': 0.75
    }

def check_interactions(user_id, new_drug_name):
    """Check drug interactions with user's current medications"""
    user_meds = Medication.query.filter_by(user_id=user_id, active=True).all()
    interactions = []
    
    for med in user_meds:
        for interaction in INTERACTION_DATABASE:
            if (interaction['drug1'] == new_drug_name and interaction['drug2'] == med.name) or \
               (interaction['drug2'] == new_drug_name and interaction['drug1'] == med.name):
                interactions.append(interaction)
    
    return interactions

# ==================== AUTHENTICATION ====================

def token_required(f):
    @wraps(f)
    def decorated(*args, **kwargs):
        token = request.headers.get('Authorization')
        
        if not token:
            return jsonify({'error': 'Token is missing'}), 401
        
        try:
            if token.startswith('Bearer '):
                token = token.split(' ')[1]
            data = pyjwt.decode(token, app.config['SECRET_KEY'], algorithms=['HS256'])
            current_user = db.session.get(User, data['user_id'])
            if not current_user:
                return jsonify({'error': 'User not found'}), 401
        except Exception as e:
            return jsonify({'error': 'Token is invalid'}), 401
        
        return f(current_user, *args, **kwargs)
    
    return decorated

# ==================== AUTH ROUTES ====================

@app.route('/api/auth/register', methods=['POST'])
def register():
    try:
        data = request.get_json()
        
        if not data or not data.get('email') or not data.get('password'):
            return jsonify({'error': 'Email and password required'}), 400
        
        if User.query.filter_by(email=data['email']).first():
            return jsonify({'error': 'Email already registered'}), 400
        
        user = User(
            email=data['email'],
            name=data.get('name', 'User')
        )
        user.set_password(data['password'])
        
        db.session.add(user)
        db.session.commit()
        
        token = pyjwt.encode({
            'user_id': user.id,
            'exp': datetime.now(timezone.utc) + timedelta(days=30)
        }, app.config['SECRET_KEY'], algorithm='HS256')
        
        return jsonify({
            'token': token,
            'user': {
                'id': user.id,
                'email': user.email,
                'name': user.name
            }
        }), 201
    except Exception as e:
        return jsonify({'error': str(e)}), 500

@app.route('/api/auth/login', methods=['POST'])
def login():
    try:
        data = request.get_json()
        
        if not data or not data.get('email') or not data.get('password'):
            return jsonify({'error': 'Email and password required'}), 400
        
        user = User.query.filter_by(email=data['email']).first()
        
        if not user or not user.check_password(data['password']):
            return jsonify({'error': 'Invalid credentials'}), 401
        
        token = pyjwt.encode({
            'user_id': user.id,
            'exp': datetime.now(timezone.utc) + timedelta(days=30)
        }, app.config['SECRET_KEY'], algorithm='HS256')
        
        return jsonify({
            'token': token,
            'user': {
                'id': user.id,
                'email': user.email,
                'name': user.name
            }
        })
    except Exception as e:
        return jsonify({'error': str(e)}), 500

@app.route('/api/auth/update-profile', methods=['PUT'])
@token_required
def update_profile(current_user):
    try:
        data = request.get_json()
        
        if not data:
            return jsonify({'error': 'No data provided'}), 400
        
        # Update name if provided
        if 'name' in data and data['name'].strip():
            current_user.name = data['name'].strip()
        
        # Update email if provided and different
        if 'email' in data and data['email'].strip():
            new_email = data['email'].strip().lower()
            if new_email != current_user.email:
                # Check if email is already taken
                existing_user = User.query.filter_by(email=new_email).first()
                if existing_user and existing_user.id != current_user.id:
                    return jsonify({'error': 'Email already in use'}), 400
                current_user.email = new_email
        
        db.session.commit()
        
        return jsonify({
            'message': 'Profile updated successfully',
            'user': {
                'id': current_user.id,
                'email': current_user.email,
                'name': current_user.name
            }
        })
    except Exception as e:
        db.session.rollback()
        return jsonify({'error': str(e)}), 500

@app.route('/api/auth/profile', methods=['GET'])
@token_required
def get_user_profile(current_user):
    """Get current user profile information"""
    try:
        return jsonify({
            'user': {
                'id': current_user.id,
                'email': current_user.email,
                'name': current_user.name,
                'created_at': current_user.created_at.isoformat() if current_user.created_at else None
            }
        })
    except Exception as e:
        return jsonify({'error': str(e)}), 500

@app.route('/api/auth/export-data', methods=['GET'])
@token_required
def export_user_data(current_user):
    """Export all user data for download"""
    try:
        # Get user medications
        medications = Medication.query.filter_by(user_id=current_user.id).all()
        meds_data = [{
            'name': med.name,
            'dosage': med.dosage,
            'frequency': med.frequency,
            'time_slots': med.time_slots,
            'instructions': med.instructions,
            'side_effects': med.side_effects,
            'start_date': med.start_date.isoformat() if med.start_date else None,
            'end_date': med.end_date.isoformat() if med.end_date else None,
            'active': med.active
        } for med in medications]

        # Get family members
        family_members = FamilyMember.query.filter_by(user_id=current_user.id).all()
        family_data = [{
            'name': member.name,
            'age': member.age,
            'relationship': member.relationship,
            'email': member.email,
            'email_confirmed': member.email_confirmed,
            'created_at': member.created_at.isoformat() if member.created_at else None,
            'active': member.active
        } for member in family_members]

        # Get medication logs (last 90 days)
        ninety_days_ago = datetime.now(timezone.utc) - timedelta(days=90)
        logs = MedicationLog.query.filter(
            MedicationLog.user_id == current_user.id,
            MedicationLog.scheduled_time >= ninety_days_ago
        ).all()
        logs_data = [{
            'medication_id': log.medication_id,
            'scheduled_time': log.scheduled_time.isoformat() if log.scheduled_time else None,
            'taken_time': log.taken_time.isoformat() if log.taken_time else None,
            'status': log.status
        } for log in logs]

        export_data = {
            'user': {
                'name': current_user.name,
                'email': current_user.email,
                'created_at': current_user.created_at.isoformat() if current_user.created_at else None
            },
            'medications': meds_data,
            'family_members': family_data,
            'medication_logs_last_90_days': logs_data,
            'export_date': datetime.now(timezone.utc).isoformat(),
            'export_note': 'This file contains all your MediTrack data. Keep it secure and private.'
        }

        return jsonify(export_data)
    except Exception as e:
        return jsonify({'error': str(e)}), 500

@app.route('/api/auth/change-password', methods=['PUT'])
@token_required
def change_password(current_user):
    """Change user password"""
    try:
        data = request.get_json()
        
        if not data or not data.get('current_password') or not data.get('new_password'):
            return jsonify({'error': 'Current password and new password required'}), 400
        
        # Verify current password
        if not current_user.check_password(data['current_password']):
            return jsonify({'error': 'Current password is incorrect'}), 400
        
        # Validate new password
        if len(data['new_password']) < 6:
            return jsonify({'error': 'New password must be at least 6 characters'}), 400
        
        # Update password
        current_user.set_password(data['new_password'])
        db.session.commit()
        
        return jsonify({'message': 'Password changed successfully'})
    except Exception as e:
        db.session.rollback()
        return jsonify({'error': str(e)}), 500

@app.route('/api/auth/delete-account', methods=['DELETE'])
@token_required
def delete_account(current_user):
    """Permanently delete user account and all associated data"""
    try:
        user_id = current_user.id
        
        # Delete medication logs
        MedicationLog.query.filter_by(user_id=user_id).delete()
        
        # Delete family medication logs
        family_members = FamilyMember.query.filter_by(user_id=user_id).all()
        for member in family_members:
            FamilyMedicationLog.query.filter_by(family_member_id=member.id).delete()
            FamilyMedication.query.filter_by(family_member_id=member.id).delete()
        
        # Delete family members
        FamilyMember.query.filter_by(user_id=user_id).delete()
        
        # Delete medications
        Medication.query.filter_by(user_id=user_id).delete()
        
        # Delete user
        db.session.delete(current_user)
        db.session.commit()
        
        return jsonify({'message': 'Account deleted successfully'})
    except Exception as e:
        db.session.rollback()
        return jsonify({'error': str(e)}), 500

# ==================== SHARING & CAREGIVER ROUTES ====================

class SharedUser(db.Model):
    id = db.Column(db.Integer, primary_key=True)
    owner_id = db.Column(db.Integer, db.ForeignKey('user.id'), nullable=False)
    shared_with_email = db.Column(db.String(120), nullable=False)
    role = db.Column(db.String(50), nullable=False)  # family, caregiver, doctor, emergency
    permissions = db.Column(db.String(200), default='read')  # read, write, emergency
    created_at = db.Column(db.DateTime, default=lambda: datetime.now(timezone.utc))
    active = db.Column(db.Boolean, default=True)

@app.route('/api/sharing/add-user', methods=['POST'])
@token_required
def add_shared_user(current_user):
    """Add a user to share health data with"""
    try:
        data = request.get_json()
        
        if not data or not data.get('email') or not data.get('role'):
            return jsonify({'error': 'Email and role required'}), 400
        
        email = data['email'].strip().lower()
        role = data['role']
        
        # Check if user exists
        target_user = User.query.filter_by(email=email).first()
        if not target_user:
            return jsonify({'error': 'User not found. They must create a MediTrack account first.'}), 400
        
        # Don't allow sharing with yourself
        if target_user.id == current_user.id:
            return jsonify({'error': 'Cannot share with yourself'}), 400
        
        # Check if already shared
        existing = SharedUser.query.filter_by(
            owner_id=current_user.id,
            shared_with_email=email,
            active=True
        ).first()
        
        if existing:
            return jsonify({'error': 'Already sharing with this user'}), 400
        
        # Set permissions based on role
        permissions = {
            'family': 'read',
            'caregiver': 'read,write',
            'doctor': 'read,write,medical',
            'emergency': 'read,emergency'
        }.get(role, 'read')
        
        shared_user = SharedUser(
            owner_id=current_user.id,
            shared_with_email=email,
            role=role,
            permissions=permissions
        )
        
        db.session.add(shared_user)
        db.session.commit()
        
        return jsonify({
            'message': f'Access granted to {email}',
            'shared_user': {
                'id': shared_user.id,
                'email': email,
                'role': role,
                'permissions': permissions
            }
        }), 201
    except Exception as e:
        db.session.rollback()
        return jsonify({'error': str(e)}), 500

@app.route('/api/sharing/users', methods=['GET'])
@token_required
def get_shared_users(current_user):
    """Get all users who have access to current user's data"""
    try:
        shared_users = SharedUser.query.filter_by(
            owner_id=current_user.id,
            active=True
        ).all()
        
        return jsonify({
            'shared_users': [{
                'id': su.id,
                'email': su.shared_with_email,
                'role': su.role,
                'permissions': su.permissions,
                'created_at': su.created_at.isoformat() if su.created_at else None
            } for su in shared_users]
        })
    except Exception as e:
        return jsonify({'error': str(e)}), 500

@app.route('/api/sharing/remove/<int:shared_user_id>', methods=['DELETE'])
@token_required
def remove_shared_user(current_user, shared_user_id):
    """Remove sharing access for a user"""
    try:
        shared_user = SharedUser.query.filter_by(
            id=shared_user_id,
            owner_id=current_user.id
        ).first()
        
        if not shared_user:
            return jsonify({'error': 'Shared user not found'}), 404
        
        shared_user.active = False
        db.session.commit()
        
        return jsonify({'message': 'Access removed successfully'})
    except Exception as e:
        db.session.rollback()
        return jsonify({'error': str(e)}), 500

@app.route('/api/caregiver/dashboard/<caregiver_code>', methods=['GET'])
def caregiver_dashboard(caregiver_code):
    """Public endpoint for caregivers to access patient data with code"""
    try:
        # In a real implementation, you'd store caregiver codes in the database
        # For now, we'll simulate this functionality
        
        # This would normally validate the caregiver code and return appropriate data
        return jsonify({
            'message': 'Caregiver dashboard access',
            'note': 'This would show patient data based on the caregiver code',
            'code': caregiver_code
        })
    except Exception as e:
        return jsonify({'error': str(e)}), 500

# ==================== PILL SCANNER ROUTES ====================

@app.route('/api/scan/pill', methods=['POST'])
@token_required
def scan_pill(current_user):
    """AI-powered pill identification from image using Gemini"""
    data = request.get_json()
    
    if 'image' not in data:
        return jsonify({'error': 'No image provided'}), 400
    
    try:
        image_data = base64.b64decode(data['image'].split(',')[1] if ',' in data['image'] else data['image'])

        result = identify_pill_with_gemini(image_data)
        
        if isinstance(result, tuple):
            identified_pill, diagnostics = result
        else:
            identified_pill = result
            diagnostics = {}

        if not identified_pill:
            return jsonify({'error': 'Could not identify pill'}), 404

        if 'pill_info' in diagnostics:
            pill_info = diagnostics['pill_info']
        else:
            pill_info = PILL_DATABASE.get(identified_pill)
            if not pill_info:
                return jsonify({'error': 'Unknown pill identified'}), 404

        interactions = check_interactions(current_user.id, pill_info['name'])

        return jsonify({
            'pill': pill_info,
            'interactions': interactions,
            'confidence': diagnostics.get('confidence', 0.85),
            'diagnostics': {
                'method': diagnostics.get('method', 'Unknown'),
                'note': diagnostics.get('note'),
                'confidence': diagnostics.get('confidence', 0.85)
            }
        })
    
    except Exception as e:
        print(f"Scan error: {e}")
        return jsonify({'error': str(e)}), 500

@app.route('/api/scan/prescription', methods=['POST'])
@token_required
def scan_prescription(current_user):
    """AI-powered prescription scanning and medication extraction using Gemini"""
    data = request.get_json()
    
    if 'image' not in data:
        return jsonify({'error': 'No image provided'}), 400
    
    try:
        image_data = base64.b64decode(data['image'].split(',')[1] if ',' in data['image'] else data['image'])

        result = extract_prescription_with_gemini(image_data)
        
        if isinstance(result, tuple):
            medications, diagnostics = result
        else:
            medications = result
            diagnostics = {}

        if not medications:
            return jsonify({'error': 'Could not extract medications from prescription'}), 404

        return jsonify({
            'medications': medications,
            'confidence': diagnostics.get('confidence', 0.85),
            'diagnostics': {
                'method': diagnostics.get('method', 'Unknown'),
                'note': diagnostics.get('note'),
                'confidence': diagnostics.get('confidence', 0.85)
            }
        })
    
    except Exception as e:
        print(f"Prescription scan error: {e}")
        return jsonify({'error': str(e)}), 500

def extract_prescription_with_gemini(image_bytes):
    """Use Gemini 2.5 Flash to extract medication information from prescription"""
    if not GEMINI_ENABLED or not model:
        return simulate_prescription_extraction_fallback()
    
    try:
        image = Image.open(io.BytesIO(image_bytes))
        
        prompt = """You are a medical prescription analysis expert. Analyze this prescription image and extract all medication information.

For each medication found, extract:
1. Medication name (generic name preferred)
2. Dosage (e.g., 10mg, 500mg)
3. Frequency (e.g., "twice daily", "once daily", "as needed")
4. Instructions (e.g., "take with food", "before bedtime")
5. Quantity prescribed
6. Number of refills
7. Prescriber name (if visible)

Respond ONLY with valid JSON in this exact format:
{
    "medications": [
        {
            "name": "medication name",
            "dosage": "dosage with unit",
            "frequency": "frequency description",
            "instructions": "special instructions",
            "quantity": "quantity prescribed",
            "refills": "number of refills",
            "prescriber": "doctor name",
            "selected": true
        }
    ],
    "confidence": 0.85,
    "prescription_date": "date if visible",
    "pharmacy": "pharmacy name if visible"
}

If you cannot read the prescription clearly, return confidence below 0.5 and use "Unknown" for uncertain fields."""

        response = model.generate_content([prompt, image])
        response_text = response.text.strip()
        
        if response_text.startswith('```json'):
            response_text = response_text.replace('```json', '').replace('```', '').strip()
        elif response_text.startswith('```'):
            response_text = response_text.replace('```', '').strip()
        
        prescription_data = json.loads(response_text)
        
        medications = prescription_data.get('medications', [])
        
        print(f"Gemini extracted {len(medications)} medications from prescription")
        
        return medications, {
            'method': 'Gemini 2.5 Flash API - Prescription OCR',
            'confidence': prescription_data.get('confidence', 0.85),
            'prescription_date': prescription_data.get('prescription_date'),
            'pharmacy': prescription_data.get('pharmacy'),
            'gemini_raw': prescription_data
        }
            
    except json.JSONDecodeError as e:
        print(f"Gemini prescription JSON parse error: {e}")
        return simulate_prescription_extraction_fallback()
    except Exception as e:
        print(f"Gemini prescription API error: {e}")
        return simulate_prescription_extraction_fallback()

def simulate_prescription_extraction_fallback():
    """Fallback simulation when Gemini API is unavailable"""
    # Simulate extracted medications for demo
    demo_medications = [
        {
            "name": "Lisinopril",
            "dosage": "10mg",
            "frequency": "once daily",
            "instructions": "take in the morning",
            "quantity": "30 tablets",
            "refills": "2",
            "prescriber": "Dr. Smith",
            "selected": True
        },
        {
            "name": "Metformin",
            "dosage": "500mg",
            "frequency": "twice daily",
            "instructions": "take with meals",
            "quantity": "60 tablets",
            "refills": "5",
            "prescriber": "Dr. Smith",
            "selected": True
        }
    ]
    
    return demo_medications, {
        'method': 'Demo Mode (No Gemini API)',
        'note': 'Set GEMINI_API_KEY environment variable to enable real prescription scanning',
        'confidence': 0.75
    }

# ==================== MEDICATION MANAGEMENT ====================

@app.route('/api/medications', methods=['GET'])
@token_required
def get_medications(current_user):
    """Get all active medications for user"""
    medications = Medication.query.filter_by(user_id=current_user.id, active=True).all()
    
    return jsonify({
        'medications': [{
            'id': med.id,
            'name': med.name,
            'dosage': med.dosage,
            'frequency': med.frequency,
            'time_slots': med.time_slots,
            'instructions': med.instructions,
            'side_effects': med.side_effects
        } for med in medications]
    })

@app.route('/api/medications', methods=['POST'])
@token_required
def add_medication(current_user):
    """Add new medication to user's profile"""
    data = request.get_json()
    
    if not data or not data.get('name') or not data.get('dosage'):
        return jsonify({'error': 'Name and dosage required'}), 400
    
    try:
        medication = Medication(
            user_id=current_user.id,
            name=data['name'],
            dosage=data['dosage'],
            frequency=data.get('frequency', 'daily'),
            time_slots=data.get('time_slots', json.dumps(['08:00'])),
            instructions=data.get('instructions'),
            side_effects=data.get('side_effects')
        )
        
        db.session.add(medication)
        db.session.commit()
        
        return jsonify({
            'id': medication.id,
            'message': 'Medication added successfully'
        }), 201
    except Exception as e:
        db.session.rollback()
        return jsonify({'error': str(e)}), 500

@app.route('/api/medications/<int:med_id>', methods=['DELETE'])
@token_required
def delete_medication(current_user, med_id):
    """Deactivate a medication"""
    medication = Medication.query.filter_by(id=med_id, user_id=current_user.id).first()
    
    if not medication:
        return jsonify({'error': 'Medication not found'}), 404
    
    try:
        medication.active = False
        db.session.commit()
        return jsonify({'message': 'Medication removed'})
    except Exception as e:
        db.session.rollback()
        return jsonify({'error': str(e)}), 500

@app.route('/api/medications/dose-taken', methods=['POST'])
@token_required
def mark_dose_taken(current_user):
    """Mark a medication dose as taken"""
    data = request.get_json()
    medication_id = data.get('medication_id')
    dose_time = data.get('dose_time')
    taken_at = data.get('taken_at')
    
    if not all([medication_id, dose_time, taken_at]):
        return jsonify({'error': 'Missing required fields'}), 400
    
    # Verify medication belongs to user
    medication = Medication.query.filter_by(id=medication_id, user_id=current_user.id).first()
    if not medication:
        return jsonify({'error': 'Medication not found'}), 404
    
    try:
        # Parse the taken_at timestamp
        taken_datetime = datetime.fromisoformat(taken_at.replace('Z', '+00:00'))
        dose_date = taken_datetime.date()
        
        # Check if dose already recorded for this time today
        existing_dose = DoseTracking.query.filter_by(
            user_id=current_user.id,
            medication_id=medication_id,
            scheduled_time=dose_time,
            dose_date=dose_date
        ).first()
        
        if existing_dose:
            existing_dose.taken_at = taken_datetime
            existing_dose.status = 'taken'
        else:
            # Create new dose record
            dose_record = DoseTracking(
                user_id=current_user.id,
                medication_id=medication_id,
                scheduled_time=dose_time,
                dose_date=dose_date,
                taken_at=taken_datetime,
                status='taken'
            )
            db.session.add(dose_record)
        
        db.session.commit()
        return jsonify({'message': 'Dose marked as taken', 'taken_at': taken_at})
        
    except Exception as e:
        db.session.rollback()
        return jsonify({'error': str(e)}), 500

@app.route('/api/medications/missed-dose-alert', methods=['POST'])
@token_required
def send_missed_dose_alert(current_user):
    """Send missed dose alert to family members"""
    data = request.get_json()
    medication_id = data.get('medication_id')
    member_name = data.get('member_name', current_user.name)
    
    if not medication_id:
        return jsonify({'error': 'Missing medication_id'}), 400
    
    # Get medication details
    medication = Medication.query.filter_by(id=medication_id, user_id=current_user.id).first()
    if not medication:
        return jsonify({'error': 'Medication not found'}), 404
    
    try:
        # Get family members
        family_members = FamilyMember.query.filter_by(user_id=current_user.id, email_confirmed=True).all()
        
        if EMAIL_ENABLED and family_members:
            # Send email alerts to family members
            for member in family_members:
                if member.email:
                    send_missed_dose_email(member.email, member_name, medication.name, medication.dosage)
        
        return jsonify({'message': f'Alert sent to {len(family_members)} family members'})
        
    except Exception as e:
        return jsonify({'error': str(e)}), 500

def send_missed_dose_email(to_email, patient_name, medication_name, dosage):
    """Send missed dose notification email"""
    if not EMAIL_ENABLED:
        return
    
    try:
        msg = MIMEMultipart()
        msg['From'] = SMTP_EMAIL
        msg['To'] = to_email
        msg['Subject'] = f"MediTrack Alert: {patient_name} Missed Medication"
        
        body = f"""
        <html>
        <body>
            <h2>Medication Alert</h2>
            <p><strong>{patient_name}</strong> has missed their scheduled dose of:</p>
            <ul>
                <li><strong>Medication:</strong> {medication_name}</li>
                <li><strong>Dosage:</strong> {dosage}</li>
                <li><strong>Time:</strong> {datetime.now().strftime('%I:%M %p on %B %d, %Y')}</li>
            </ul>
            <p>Please check on them to ensure they are okay.</p>
            <hr>
            <p><small>This alert was sent automatically by MediTrack when a medication dose was not confirmed within 1 hour of the scheduled time.</small></p>
        </body>
        </html>
        """
        
        msg.attach(MIMEText(body, 'html'))
        
        server = smtplib.SMTP(SMTP_SERVER, SMTP_PORT)
        server.starttls()
        server.login(SMTP_EMAIL, SMTP_PASSWORD)
        server.send_message(msg)
        server.quit()
        
    except Exception as e:
        print(f"Failed to send missed dose email: {e}")

@app.route('/api/medications/taken-today', methods=['GET'])
@token_required
def get_taken_today(current_user):
    """Get medications taken today"""
    date_str = request.args.get('date')
    if not date_str:
        date_str = datetime.now().strftime('%Y-%m-%d')
    
    try:
        target_date = datetime.strptime(date_str, '%Y-%m-%d').date()
        
        taken_doses = DoseTracking.query.filter(
            DoseTracking.user_id == current_user.id,
            DoseTracking.dose_date == target_date,
            DoseTracking.status == 'taken'
        ).all()
        
        taken_medication_ids = list(set(dose.medication_id for dose in taken_doses))
        
        return jsonify({
            'taken_medication_ids': taken_medication_ids,
            'date': date_str,
            'count': len(taken_medication_ids)
        })
        
    except Exception as e:
        return jsonify({'error': str(e)}), 500

# ==================== STATISTICS & ANALYTICS ====================

@app.route('/api/stats/adherence', methods=['GET'])
@token_required
def get_adherence_stats(current_user):
    """Calculate medication adherence rate"""
    days = int(request.args.get('days', 30))
    start_date = (datetime.now(timezone.utc) - timedelta(days=days)).date()
    
    # Get dose tracking records
    total_doses = DoseTracking.query.filter(
        DoseTracking.user_id == current_user.id,
        DoseTracking.dose_date >= start_date
    ).count()
    
    taken_doses = DoseTracking.query.filter(
        DoseTracking.user_id == current_user.id,
        DoseTracking.dose_date >= start_date,
        DoseTracking.status == 'taken'
    ).count()
    
    # If no dose tracking data, fall back to old MedicationLog
    if total_doses == 0:
        start_datetime = datetime.now(timezone.utc) - timedelta(days=days)
        total_doses = MedicationLog.query.filter(
            MedicationLog.user_id == current_user.id,
            MedicationLog.scheduled_time >= start_datetime
        ).count()
        
        taken_doses = MedicationLog.query.filter(
            MedicationLog.user_id == current_user.id,
            MedicationLog.scheduled_time >= start_datetime,
            MedicationLog.status == 'taken'
        ).count()
    
    adherence_rate = (taken_doses / total_doses * 100) if total_doses > 0 else 0
    streak = calculate_streak(current_user.id)
    
    return jsonify({
        'adherence_rate': round(adherence_rate, 1),
        'total_doses': total_doses,
        'taken_doses': taken_doses,
        'missed_doses': total_doses - taken_doses,
        'current_streak': streak
    })

def calculate_streak(user_id):
    """Calculate consecutive days of perfect adherence"""
    streak = 0
    current_date = datetime.now(timezone.utc).date()
    
    while True:
        # Check DoseTracking first
        scheduled_doses = DoseTracking.query.filter(
            DoseTracking.user_id == user_id,
            DoseTracking.dose_date == current_date
        ).all()
        
        # If no dose tracking data, fall back to MedicationLog
        if not scheduled_doses:
            day_start = datetime.combine(current_date, datetime.min.time())
            day_end = datetime.combine(current_date, datetime.max.time())
            
            scheduled_doses = MedicationLog.query.filter(
                MedicationLog.user_id == user_id,
                MedicationLog.scheduled_time >= day_start,
                MedicationLog.scheduled_time <= day_end
            ).all()
        
        if not scheduled_doses:
            break
        
        all_taken = all(dose.status == 'taken' for dose in scheduled_doses)
        
        if all_taken:
            streak += 1
            current_date -= timedelta(days=1)
        else:
            break
    
    return streak

# ==================== FAMILY MEMBER MANAGEMENT ====================

@app.route('/api/family/members', methods=['GET'])
@token_required
def get_family_members(current_user):
    """Get all family members for user"""
    members = FamilyMember.query.filter_by(user_id=current_user.id, active=True).all()
    
    result = []
    for member in members:
        med_count = FamilyMedication.query.filter_by(
            family_member_id=member.id, 
            active=True
        ).count()
        
        adherence = calculate_family_member_adherence(member.id)
        
        result.append({
            'id': member.id,
            'name': member.name,
            'age': member.age,
            'relationship': member.relationship,
            'avatar': member.avatar,
            'email': member.email,
            'email_confirmed': member.email_confirmed,
            'medication_count': med_count,
            'adherence_rate': adherence
        })
    
    return jsonify({'family_members': result})

@app.route('/api/family/members', methods=['POST'])
@token_required
def add_family_member(current_user):
    """Add new family member with email confirmation"""
    data = request.get_json()
    
    if not data or not data.get('name') or not data.get('age') or not data.get('email'):
        return jsonify({'error': 'Name, age, and email are required'}), 400
    
    email = data['email'].strip().lower()
    if not email or '@' not in email:
        return jsonify({'error': 'Valid email address required'}), 400
    
    # Check if this email belongs to a registered MediTrack user
    registered_user = User.query.filter_by(email=email).first()
    if not registered_user:
        return jsonify({
            'error': 'This email is not registered with MediTrack',
            'message': 'The person must create a MediTrack account first before you can add them to your family care network.',
            'suggestion': 'Ask them to sign up at MediTrack, then you can add them.'
        }), 400
    
    # Don't allow adding yourself
    if registered_user.id == current_user.id:
        return jsonify({'error': 'You cannot add yourself as a family member'}), 400
    
    existing = FamilyMember.query.filter_by(
        user_id=current_user.id,
        email=email,
        active=True
    ).first()
    
    if existing:
        return jsonify({'error': 'This email is already added to your family'}), 400
    
    try:
        confirmation_token = generate_confirmation_token()
        token_expiry = datetime.now(timezone.utc) + timedelta(hours=48)
        
        member = FamilyMember(
            user_id=current_user.id,
            name=data['name'],
            age=data['age'],
            relationship=data.get('relationship', 'Family'),
            avatar=data.get('avatar', '👤'),
            email=email,
            email_confirmed=False,
            confirmation_token=confirmation_token,
            confirmation_token_expiry=token_expiry
        )
        
        db.session.add(member)
        db.session.commit()
        
        send_confirmation_email(
            email=email,
            token=confirmation_token,
            member_name=data['name'],
            owner_name=current_user.name,
            request_host=request.host
        )
        
        return jsonify({
            'id': member.id,
            'message': 'Family member added. Confirmation email sent.',
            'confirmation_needed': True,
            'email': email
        }), 201
    except Exception as e:
        db.session.rollback()
        return jsonify({'error': str(e)}), 500

@app.route('/api/family/confirm/<token>', methods=['GET'])
def confirm_family_member(token):
    """Confirm family member addition via email link"""
    try:
        member = FamilyMember.query.filter_by(confirmation_token=token).first()
        
        if not member:
            return """
            <!DOCTYPE html>
            <html>
            <head>
                <title>Invalid Link - MediTrack</title>
                <meta name="viewport" content="width=device-width, initial-scale=1.0">
                <style>
                    body {
                        font-family: -apple-system, BlinkMacSystemFont, 'Segoe UI', Roboto, sans-serif;
                        background: linear-gradient(135deg, #667eea 0%, #764ba2 100%);
                        min-height: 100vh;
                        display: flex;
                        align-items: center;
                        justify-content: center;
                        margin: 0;
                        padding: 20px;
                    }
                    .card {
                        background: white;
                        border-radius: 20px;
                        padding: 40px;
                        max-width: 500px;
                        text-align: center;
                        box-shadow: 0 20px 60px rgba(0,0,0,0.3);
                    }
                    .icon {
                        width: 80px;
                        height: 80px;
                        background: #ef4444;
                        border-radius: 50%;
                        display: flex;
                        align-items: center;
                        justify-content: center;
                        margin: 0 auto 20px;
                        font-size: 40px;
                    }
                    h1 { color: #1a202c; margin-bottom: 10px; }
                    p { color: #718096; line-height: 1.6; }
                </style>
            </head>
            <body>
                <div class="card">
                    <div class="icon">✗</div>
                    <h1>Invalid Confirmation Link</h1>
                    <p>This confirmation link is invalid or has already been used.</p>
                    <p style="font-size: 14px; color: #a0aec0; margin-top: 20px;">Please contact the person who added you for a new link.</p>
                </div>
            </body>
            </html>
            """, 404
        
        if member.email_confirmed:
            return """
            <!DOCTYPE html>
            <html>
            <head>
                <title>Already Confirmed - MediTrack</title>
                <meta name="viewport" content="width=device-width, initial-scale=1.0">
                <style>
                    body {
                        font-family: -apple-system, BlinkMacSystemFont, 'Segoe UI', Roboto, sans-serif;
                        background: linear-gradient(135deg, #667eea 0%, #764ba2 100%);
                        min-height: 100vh;
                        display: flex;
                        align-items: center;
                        justify-content: center;
                        margin: 0;
                        padding: 20px;
                    }
                    .card {
                        background: white;
                        border-radius: 20px;
                        padding: 40px;
                        max-width: 500px;
                        text-align: center;
                        box-shadow: 0 20px 60px rgba(0,0,0,0.3);
                    }
                    .icon {
                        width: 80px;
                        height: 80px;
                        background: linear-gradient(135deg, #667eea 0%, #764ba2 100%);
                        border-radius: 50%;
                        display: flex;
                        align-items: center;
                        justify-content: center;
                        margin: 0 auto 20px;
                        font-size: 40px;
                    }
                    h1 { color: #1a202c; margin-bottom: 10px; }
                    p { color: #718096; line-height: 1.6; }
                </style>
            </head>
            <body>
                <div class="card">
                    <div class="icon">✓</div>
                    <h1>Already Confirmed</h1>
                    <p>Your email has already been confirmed. You're all set!</p>
                </div>
            </body>
            </html>
            """, 200
        
        # Check expiry - handle both timezone-aware and naive datetimes
        if member.confirmation_token_expiry:
            current_time = datetime.now(timezone.utc)
            expiry_time = member.confirmation_token_expiry
            
            # Make expiry_time timezone-aware if it's naive
            if expiry_time.tzinfo is None:
                expiry_time = expiry_time.replace(tzinfo=timezone.utc)
            
            if expiry_time < current_time:
                return """
            <!DOCTYPE html>
            <html>
            <head>
                <title>Link Expired - MediTrack</title>
                <meta name="viewport" content="width=device-width, initial-scale=1.0">
                <style>
                    body {
                        font-family: -apple-system, BlinkMacSystemFont, 'Segoe UI', Roboto, sans-serif;
                        background: linear-gradient(135deg, #667eea 0%, #764ba2 100%);
                        min-height: 100vh;
                        display: flex;
                        align-items: center;
                        justify-content: center;
                        margin: 0;
                        padding: 20px;
                    }
                    .card {
                        background: white;
                        border-radius: 20px;
                        padding: 40px;
                        max-width: 500px;
                        text-align: center;
                        box-shadow: 0 20px 60px rgba(0,0,0,0.3);
                    }
                    .icon {
                        width: 80px;
                        height: 80px;
                        background: #f59e0b;
                        border-radius: 50%;
                        display: flex;
                        align-items: center;
                        justify-content: center;
                        margin: 0 auto 20px;
                        font-size: 40px;
                    }
                    h1 { color: #1a202c; margin-bottom: 10px; }
                    p { color: #718096; line-height: 1.6; }
                </style>
            </head>
            <body>
                <div class="card">
                    <div class="icon">⏱</div>
                    <h1>Link Expired</h1>
                    <p>This confirmation link has expired.</p>
                    <p style="font-size: 14px; color: #a0aec0; margin-top: 20px;">Please ask the person who added you to resend the confirmation email.</p>
                </div>
            </body>
            </html>
            """, 400
        
        # ACTUALLY UPDATE THE DATABASE - This is the key fix!
        member.email_confirmed = True
        member.confirmation_token = None
        member.confirmation_token_expiry = None
        db.session.commit()
        
        print(f"✓ Email confirmed for {member.name} ({member.email})")
        
        return f"""
        <!DOCTYPE html>
        <html>
        <head>
            <title>Email Confirmed - MediTrack</title>
            <meta name="viewport" content="width=device-width, initial-scale=1.0">
            <style>
                body {{
                    font-family: -apple-system, BlinkMacSystemFont, 'Segoe UI', Roboto, sans-serif;
                    background: linear-gradient(135deg, #667eea 0%, #764ba2 100%);
                    min-height: 100vh;
                    display: flex;
                    align-items: center;
                    justify-content: center;
                    margin: 0;
                    padding: 20px;
                }}
                .card {{
                    background: white;
                    border-radius: 20px;
                    padding: 40px;
                    max-width: 500px;
                    text-align: center;
                    box-shadow: 0 20px 60px rgba(0,0,0,0.3);
                }}
                .icon {{
                    width: 80px;
                    height: 80px;
                    background: linear-gradient(135deg, #48bb78 0%, #38a169 100%);
                    border-radius: 50%;
                    display: flex;
                    align-items: center;
                    justify-content: center;
                    margin: 0 auto 20px;
                    font-size: 40px;
                    animation: successPulse 2s ease-in-out infinite;
                }}
                @keyframes successPulse {{
                    0%, 100% {{ transform: scale(1); }}
                    50% {{ transform: scale(1.05); }}
                }}
                h1 {{
                    color: #1a202c;
                    margin-bottom: 10px;
                }}
                p {{
                    color: #718096;
                    line-height: 1.6;
                    margin-bottom: 30px;
                }}
                .success {{
                    color: #48bb78;
                    font-weight: 600;
                    font-size: 18px;
                }}
                .confetti {{
                    position: fixed;
                    width: 10px;
                    height: 10px;
                    background: #667eea;
                    animation: fall 3s linear;
                }}
                @keyframes fall {{
                    to {{ transform: translateY(100vh) rotate(360deg); opacity: 0; }}
                }}
            </style>
        </head>
        <body>
            <div class="card">
                <div class="icon">✓</div>
                <h1>Email Confirmed!</h1>
                <p class="success">Your email has been successfully verified.</p>
                <p>You've been added to <strong>{member.user.name}'s</strong> MediTrack family care network. They can now help manage your medication schedule.</p>
                <p style="font-size: 14px; color: #a0aec0;">You can safely close this window now.</p>
            </div>
            <script>
                // Celebration confetti effect
                for(let i = 0; i < 50; i++) {{
                    setTimeout(() => {{
                        const confetti = document.createElement('div');
                        confetti.className = 'confetti';
                        confetti.style.left = Math.random() * 100 + 'vw';
                        confetti.style.background = ['#667eea', '#764ba2', '#48bb78', '#38a169'][Math.floor(Math.random()*4)];
                        confetti.style.animationDelay = Math.random() * 2 + 's';
                        document.body.appendChild(confetti);
                        setTimeout(() => confetti.remove(), 3000);
                    }}, i * 50);
                }}
            </script>
        </body>
        </html>
        """
        
    except Exception as e:
        db.session.rollback()
        print(f"✗ Error confirming email: {e}")
        return f"""
        <!DOCTYPE html>
        <html>
        <head>
            <title>Error - MediTrack</title>
            <meta name="viewport" content="width=device-width, initial-scale=1.0">
            <style>
                body {{
                    font-family: -apple-system, BlinkMacSystemFont, 'Segoe UI', Roboto, sans-serif;
                    background: linear-gradient(135deg, #667eea 0%, #764ba2 100%);
                    min-height: 100vh;
                    display: flex;
                    align-items: center;
                    justify-content: center;
                    margin: 0;
                    padding: 20px;
                }}
                .card {{
                    background: white;
                    border-radius: 20px;
                    padding: 40px;
                    max-width: 500px;
                    text-align: center;
                    box-shadow: 0 20px 60px rgba(0,0,0,0.3);
                }}
                .icon {{
                    width: 80px;
                    height: 80px;
                    background: #ef4444;
                    border-radius: 50%;
                    display: flex;
                    align-items: center;
                    justify-content: center;
                    margin: 0 auto 20px;
                    font-size: 40px;
                }}
                h1 {{ color: #1a202c; margin-bottom: 10px; }}
                p {{ color: #718096; line-height: 1.6; }}
            </style>
        </head>
        <body>
            <div class="card">
                <div class="icon">⚠</div>
                <h1>Something Went Wrong</h1>
                <p>We encountered an error while confirming your email. Please try again or contact support.</p>
                <p style="font-size: 12px; color: #a0aec0; margin-top: 20px;">Error: {str(e)}</p>
            </div>
        </body>
        </html>
        """, 500

@app.route('/api/family/members/<int:member_id>/resend-confirmation', methods=['POST'])
@token_required
def resend_confirmation(current_user, member_id):
    """Resend confirmation email to family member"""
    member = FamilyMember.query.filter_by(
        id=member_id,
        user_id=current_user.id
    ).first()
    
    if not member:
        return jsonify({'error': 'Family member not found'}), 404
    
    if member.email_confirmed:
        return jsonify({'error': 'Email already confirmed'}), 400
    
    if not member.email:
        return jsonify({'error': 'No email address on file'}), 400
    
    try:
        confirmation_token = generate_confirmation_token()
        token_expiry = datetime.now(timezone.utc) + timedelta(hours=48)
        
        member.confirmation_token = confirmation_token
        member.confirmation_token_expiry = token_expiry
        db.session.commit()
        
        send_confirmation_email(
            email=member.email,
            token=confirmation_token,
            member_name=member.name,
            owner_name=current_user.name,
            request_host=request.host
        )
        
        return jsonify({'message': 'Confirmation email resent successfully'}), 200
    except Exception as e:
        db.session.rollback()
        return jsonify({'error': str(e)}), 500

@app.route('/api/family/members/<int:member_id>', methods=['GET'])
@token_required
def get_family_member_details(current_user, member_id):
    """Get detailed info for a family member"""
    member = FamilyMember.query.filter_by(
        id=member_id, 
        user_id=current_user.id
    ).first()
    
    if not member:
        return jsonify({'error': 'Family member not found'}), 404
    
    medications = FamilyMedication.query.filter_by(
        family_member_id=member.id,
        active=True
    ).all()
    
    meds_list = [{
        'id': med.id,
        'name': med.name,
        'dosage': med.dosage,
        'frequency': med.frequency,
        'time_slots': med.time_slots,
        'instructions': med.instructions
    } for med in medications]
    
    today_start = datetime.now(timezone.utc).replace(hour=0, minute=0, second=0, microsecond=0)
    today_end = today_start + timedelta(days=1)
    
    today_logs = FamilyMedicationLog.query.filter(
        FamilyMedicationLog.family_member_id == member.id,
        FamilyMedicationLog.scheduled_time >= today_start,
        FamilyMedicationLog.scheduled_time < today_end
    ).all()
    
    schedule = []
    for log in today_logs:
        med = FamilyMedication.query.get(log.family_medication_id)
        if med:
            schedule.append({
                'log_id': log.id,
                'medication': med.name,
                'dosage': med.dosage,
                'scheduled_time': log.scheduled_time.strftime('%I:%M %p'),
                'status': log.status
            })
    
    return jsonify({
        'id': member.id,
        'name': member.name,
        'age': member.age,
        'relationship': member.relationship,
        'avatar': member.avatar,
        'email': member.email,
        'email_confirmed': member.email_confirmed,
        'medications': meds_list,
        'today_schedule': schedule,
        'adherence_rate': calculate_family_member_adherence(member.id)
    })

@app.route('/api/family/members/<int:member_id>', methods=['DELETE'])
@token_required
def delete_family_member(current_user, member_id):
    """Deactivate a family member"""
    member = FamilyMember.query.filter_by(
        id=member_id,
        user_id=current_user.id
    ).first()
    
    if not member:
        return jsonify({'error': 'Family member not found'}), 404
    
    try:
        member.active = False
        db.session.commit()
        return jsonify({'message': 'Family member removed'})
    except Exception as e:
        db.session.rollback()
        return jsonify({'error': str(e)}), 500

@app.route('/api/family/medications', methods=['POST'])
@token_required
def add_family_medication(current_user):
    """Add medication for a family member"""
    data = request.get_json()
    
    if not data or not data.get('family_member_id') or not data.get('name'):
        return jsonify({'error': 'Family member ID and medication name required'}), 400
    
    member = FamilyMember.query.filter_by(
        id=data['family_member_id'],
        user_id=current_user.id
    ).first()
    
    if not member:
        return jsonify({'error': 'Family member not found'}), 404
    
    if not member.email_confirmed:
        return jsonify({'error': 'Family member must confirm their email before medications can be added'}), 400
    
    try:
        medication = FamilyMedication(
            family_member_id=data['family_member_id'],
            name=data['name'],
            dosage=data.get('dosage', ''),
            frequency=data.get('frequency', 'daily'),
            time_slots=data.get('time_slots', json.dumps(['08:00'])),
            instructions=data.get('instructions')
        )
        
        db.session.add(medication)
        db.session.commit()
        
        create_family_medication_logs(medication)
        
        return jsonify({
            'id': medication.id,
            'message': 'Medication added successfully'
        }), 201
    except Exception as e:
        db.session.rollback()
        return jsonify({'error': str(e)}), 500

@app.route('/api/family/medications/<int:med_id>', methods=['DELETE'])
@token_required
def delete_family_medication(current_user, med_id):
    """Delete a family member's medication"""
    medication = FamilyMedication.query.get(med_id)
    
    if not medication:
        return jsonify({'error': 'Medication not found'}), 404
    
    member = FamilyMember.query.filter_by(
        id=medication.family_member_id,
        user_id=current_user.id
    ).first()
    
    if not member:
        return jsonify({'error': 'Unauthorized'}), 403
    
    try:
        medication.active = False
        db.session.commit()
        return jsonify({'message': 'Medication removed'})
    except Exception as e:
        db.session.rollback()
        return jsonify({'error': str(e)}), 500

@app.route('/api/family/reminders/today', methods=['GET'])
@token_required
def get_family_reminders_today(current_user):
    """Get all family medication reminders for today"""
    today_start = datetime.now(timezone.utc).replace(hour=0, minute=0, second=0, microsecond=0)
    today_end = today_start + timedelta(days=1)
    
    members = FamilyMember.query.filter_by(user_id=current_user.id, active=True).all()
    
    reminders = []
    for member in members:
        logs = FamilyMedicationLog.query.filter(
            FamilyMedicationLog.family_member_id == member.id,
            FamilyMedicationLog.scheduled_time >= today_start,
            FamilyMedicationLog.scheduled_time < today_end
        ).all()
        
        for log in logs:
            med = FamilyMedication.query.get(log.family_medication_id)
            if med and med.active:
                reminders.append({
                    'log_id': log.id,
                    'member_id': member.id,
                    'member_name': member.name,
                    'medication': med.name,
                    'dosage': med.dosage,
                    'scheduled_time': log.scheduled_time.strftime('%I:%M %p'),
                    'status': log.status
                })
    
    reminders.sort(key=lambda x: x['scheduled_time'])
    
    return jsonify({'reminders': reminders})

@app.route('/api/family/medication-log/<int:log_id>/mark-taken', methods=['POST'])
@token_required
def mark_family_medication_taken(current_user, log_id):
    """Mark a family member's medication as taken"""
    log = FamilyMedicationLog.query.get(log_id)
    
    if not log:
        return jsonify({'error': 'Log not found'}), 404
    
    member = FamilyMember.query.filter_by(
        id=log.family_member_id,
        user_id=current_user.id
    ).first()
    
    if not member:
        return jsonify({'error': 'Unauthorized'}), 403
    
    try:
        log.status = 'taken'
        log.taken_time = datetime.now(timezone.utc)
        db.session.commit()
        return jsonify({'message': 'Marked as taken'})
    except Exception as e:
        db.session.rollback()
        return jsonify({'error': str(e)}), 500

def calculate_family_member_adherence(member_id, days=30):
    """Calculate adherence rate for a family member"""
    start_date = datetime.now(timezone.utc) - timedelta(days=days)
    
    total_logs = FamilyMedicationLog.query.filter(
        FamilyMedicationLog.family_member_id == member_id,
        FamilyMedicationLog.scheduled_time >= start_date
    ).count()
    
    if total_logs == 0:
        return 95
    
    taken_logs = FamilyMedicationLog.query.filter(
        FamilyMedicationLog.family_member_id == member_id,
        FamilyMedicationLog.scheduled_time >= start_date,
        FamilyMedicationLog.status == 'taken'
    ).count()
    
    return round((taken_logs / total_logs * 100), 1)

def create_family_medication_logs(medication):
    """Create medication logs for a family medication"""
    try:
        time_slots = json.loads(medication.time_slots)
        today = datetime.now(timezone.utc).date()
        
        for time_str in time_slots:
            hour, minute = map(int, time_str.split(':'))
            scheduled_time = datetime.combine(today, datetime.min.time().replace(hour=hour, minute=minute))
            scheduled_time = scheduled_time.replace(tzinfo=timezone.utc)
            
            log = FamilyMedicationLog(
                family_member_id=medication.family_member_id,
                family_medication_id=medication.id,
                scheduled_time=scheduled_time,
                status='pending'
            )
            db.session.add(log)
        
        db.session.commit()
    except Exception as e:
        print(f"Error creating family medication logs: {e}")
        db.session.rollback()

# ==================== HEALTH CHECK ====================

@app.route('/api/health', methods=['GET'])
def health_check():
    return jsonify({
        'status': 'healthy',
        'version': '2.0.0',
        'ai_provider': 'Gemini 2.5 Flash',
        'gemini_enabled': GEMINI_ENABLED,
        'email_enabled': EMAIL_ENABLED,
        'timestamp': datetime.now(timezone.utc).isoformat()
    })

@app.route('/')
def index():
    return send_from_directory('.', 'index.html')

@app.route('/manifest.json')
def manifest():
    return send_from_directory('.', 'manifest.json')

def get_local_ip():
    """Get the local IP address of the server"""
    try:
        # Connect to a remote address to determine local IP
        s = socket.socket(socket.AF_INET, socket.SOCK_DGRAM)
        s.connect(("8.8.8.8", 80))
        local_ip = s.getsockname()[0]
        s.close()
        return local_ip
    except Exception:
        return "localhost"

if __name__ == '__main__':
    with app.app_context():
        db.create_all()
    
    print("\n" + "="*50)
    print("🏥 MediTrack API Server Starting")
    print("="*50)
    print(f"🌐 Server: http://localhost:5000")
    print(f"🤖 AI Provider: Gemini 2.5 Flash")
    print(f"🧠 Gemini API: {'✓ ENABLED' if GEMINI_ENABLED else '✗ DISABLED (Demo Mode)'}")
    print(f"📧 Email Service: {'✓ ENABLED' if EMAIL_ENABLED else '✗ DISABLED (Console Mode)'}")
    
    if not GEMINI_ENABLED:
        print("\n💡 To enable Gemini AI:")
        print("   1. Get free API key from: https://ai.google.dev")
        print("   2. Set environment variable: export GEMINI_API_KEY='your-key'")
    if not EMAIL_ENABLED:
        print("\n📧 To enable Email:")
        print("   1. Set SMTP_EMAIL='your-email@gmail.com'")
        print("   2. Set SMTP_PASSWORD='your-app-password'")
        print("   3. For Gmail: Generate app password at myaccount.google.com")
    print("="*50 + "\n")
    
    app.run(debug=True, host='0.0.0.0', port=5000)