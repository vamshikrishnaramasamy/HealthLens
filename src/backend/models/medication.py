from datetime import datetime, timezone
from . import db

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

class DoseTracking(db.Model):
    id = db.Column(db.Integer, primary_key=True)
    user_id = db.Column(db.Integer, db.ForeignKey('user.id'), nullable=False)
    medication_id = db.Column(db.Integer, db.ForeignKey('medication.id'), nullable=False)
    scheduled_time = db.Column(db.String(10), nullable=False)  # HH:MM format
    dose_date = db.Column(db.Date, nullable=False)
    taken_at = db.Column(db.DateTime, nullable=True)
    status = db.Column(db.String(20), default='pending')  # pending, taken, missed
    created_at = db.Column(db.DateTime, default=lambda: datetime.now(timezone.utc))

class DrugInteraction(db.Model):
    id = db.Column(db.Integer, primary_key=True)
    drug1 = db.Column(db.String(100), nullable=False)
    drug2 = db.Column(db.String(100), nullable=False)
    severity = db.Column(db.String(20), nullable=False)  # minor, moderate, major
    description = db.Column(db.Text, nullable=False)