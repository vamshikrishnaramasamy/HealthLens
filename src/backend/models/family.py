from datetime import datetime, timezone
from . import db

class FamilyMember(db.Model):
    id = db.Column(db.Integer, primary_key=True)
    user_id = db.Column(db.Integer, db.ForeignKey('user.id'), nullable=False)
    name = db.Column(db.String(100), nullable=False)
    email = db.Column(db.String(120), nullable=False)
    age = db.Column(db.Integer, nullable=True)
    relationship = db.Column(db.String(50), nullable=False)
    avatar = db.Column(db.String(10), default='👤')
    confirmation_token = db.Column(db.String(100), unique=True)
    email_confirmed = db.Column(db.Boolean, default=False)
    connection_completed = db.Column(db.Boolean, default=False)  # True when access code is used
    active = db.Column(db.Boolean, default=True)
    created_at = db.Column(db.DateTime, default=lambda: datetime.now(timezone.utc))
    
    # Relationships
    medications = db.relationship('FamilyMedication', backref='family_member', lazy=True)

class FamilyMedication(db.Model):
    id = db.Column(db.Integer, primary_key=True)
    family_member_id = db.Column(db.Integer, db.ForeignKey('family_member.id'), nullable=False)
    name = db.Column(db.String(200), nullable=False)
    dosage = db.Column(db.String(100), nullable=False)
    frequency = db.Column(db.String(100), nullable=False)
    time_slots = db.Column(db.Text, nullable=True)  # JSON string of times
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