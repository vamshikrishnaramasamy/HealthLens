from datetime import datetime, timezone
from . import db

class MedicalCondition(db.Model):
    """User's medical conditions/diagnoses"""
    __tablename__ = 'medical_conditions'
    
    id = db.Column(db.Integer, primary_key=True)
    user_id = db.Column(db.Integer, db.ForeignKey('user.id'), nullable=False)
    name = db.Column(db.String(200), nullable=False)
    diagnosis_date = db.Column(db.Date, nullable=True)
    status = db.Column(db.String(50), default='active')  # active, resolved, chronic
    notes = db.Column(db.Text, nullable=True)
    icd_code = db.Column(db.String(20), nullable=True)  # ICD-10 code
    created_at = db.Column(db.DateTime, default=lambda: datetime.now(timezone.utc))
    
    def to_dict(self):
        return {
            'id': self.id,
            'name': self.name,
            'diagnosis_date': self.diagnosis_date.isoformat() if self.diagnosis_date else None,
            'status': self.status,
            'notes': self.notes,
            'icd_code': self.icd_code
        }

class Allergy(db.Model):
    """User's allergies"""
    __tablename__ = 'allergies'
    
    id = db.Column(db.Integer, primary_key=True)
    user_id = db.Column(db.Integer, db.ForeignKey('user.id'), nullable=False)
    allergen = db.Column(db.String(200), nullable=False)
    reaction = db.Column(db.String(200), nullable=True)
    severity = db.Column(db.String(50), default='moderate')  # mild, moderate, severe, life-threatening
    discovered_date = db.Column(db.Date, nullable=True)
    notes = db.Column(db.Text, nullable=True)
    created_at = db.Column(db.DateTime, default=lambda: datetime.now(timezone.utc))
    
    def to_dict(self):
        return {
            'id': self.id,
            'allergen': self.allergen,
            'reaction': self.reaction,
            'severity': self.severity,
            'discovered_date': self.discovered_date.isoformat() if self.discovered_date else None,
            'notes': self.notes
        }

class Surgery(db.Model):
    """User's surgical history"""
    __tablename__ = 'surgeries'
    
    id = db.Column(db.Integer, primary_key=True)
    user_id = db.Column(db.Integer, db.ForeignKey('user.id'), nullable=False)
    procedure_name = db.Column(db.String(300), nullable=False)
    surgery_date = db.Column(db.Date, nullable=True)
    hospital = db.Column(db.String(200), nullable=True)
    surgeon = db.Column(db.String(200), nullable=True)
    notes = db.Column(db.Text, nullable=True)
    created_at = db.Column(db.DateTime, default=lambda: datetime.now(timezone.utc))
    
    def to_dict(self):
        return {
            'id': self.id,
            'procedure_name': self.procedure_name,
            'surgery_date': self.surgery_date.isoformat() if self.surgery_date else None,
            'hospital': self.hospital,
            'surgeon': self.surgeon,
            'notes': self.notes
        }

class Immunization(db.Model):
    """User's immunization records"""
    __tablename__ = 'immunizations'
    
    id = db.Column(db.Integer, primary_key=True)
    user_id = db.Column(db.Integer, db.ForeignKey('user.id'), nullable=False)
    vaccine_name = db.Column(db.String(200), nullable=False)
    date_administered = db.Column(db.Date, nullable=True)
    provider = db.Column(db.String(200), nullable=True)
    lot_number = db.Column(db.String(50), nullable=True)
    next_dose_due = db.Column(db.Date, nullable=True)
    notes = db.Column(db.Text, nullable=True)
    created_at = db.Column(db.DateTime, default=lambda: datetime.now(timezone.utc))
    
    def to_dict(self):
        return {
            'id': self.id,
            'vaccine_name': self.vaccine_name,
            'date_administered': self.date_administered.isoformat() if self.date_administered else None,
            'provider': self.provider,
            'lot_number': self.lot_number,
            'next_dose_due': self.next_dose_due.isoformat() if self.next_dose_due else None,
            'notes': self.notes
        }

class PharmacyInfo(db.Model):
    """User's preferred pharmacy"""
    __tablename__ = 'pharmacy_info'
    
    id = db.Column(db.Integer, primary_key=True)
    user_id = db.Column(db.Integer, db.ForeignKey('user.id'), nullable=False, unique=True)
    pharmacy_name = db.Column(db.String(200), nullable=False)
    address = db.Column(db.String(500), nullable=True)
    phone = db.Column(db.String(20), nullable=True)
    fax = db.Column(db.String(20), nullable=True)
    email = db.Column(db.String(120), nullable=True)
    is_mail_order = db.Column(db.Boolean, default=False)
    notes = db.Column(db.Text, nullable=True)
    created_at = db.Column(db.DateTime, default=lambda: datetime.now(timezone.utc))
    updated_at = db.Column(db.DateTime, default=lambda: datetime.now(timezone.utc), onupdate=lambda: datetime.now(timezone.utc))
    
    def to_dict(self):
        return {
            'id': self.id,
            'pharmacy_name': self.pharmacy_name,
            'address': self.address,
            'phone': self.phone,
            'fax': self.fax,
            'email': self.email,
            'is_mail_order': self.is_mail_order,
            'notes': self.notes
        }

class InsuranceInfo(db.Model):
    """User's insurance information"""
    __tablename__ = 'insurance_info'
    
    id = db.Column(db.Integer, primary_key=True)
    user_id = db.Column(db.Integer, db.ForeignKey('user.id'), nullable=False)
    insurance_type = db.Column(db.String(50), default='medical')  # medical, dental, vision, pharmacy
    provider_name = db.Column(db.String(200), nullable=False)
    plan_name = db.Column(db.String(200), nullable=True)
    member_id = db.Column(db.String(100), nullable=True)
    group_number = db.Column(db.String(100), nullable=True)
    bin_number = db.Column(db.String(50), nullable=True)  # For pharmacy benefits
    pcn = db.Column(db.String(50), nullable=True)  # Processor Control Number
    phone = db.Column(db.String(20), nullable=True)
    is_primary = db.Column(db.Boolean, default=True)
    effective_date = db.Column(db.Date, nullable=True)
    expiration_date = db.Column(db.Date, nullable=True)
    created_at = db.Column(db.DateTime, default=lambda: datetime.now(timezone.utc))
    updated_at = db.Column(db.DateTime, default=lambda: datetime.now(timezone.utc), onupdate=lambda: datetime.now(timezone.utc))
    
    def to_dict(self):
        return {
            'id': self.id,
            'insurance_type': self.insurance_type,
            'provider_name': self.provider_name,
            'plan_name': self.plan_name,
            'member_id': self.member_id,
            'group_number': self.group_number,
            'bin_number': self.bin_number,
            'pcn': self.pcn,
            'phone': self.phone,
            'is_primary': self.is_primary,
            'effective_date': self.effective_date.isoformat() if self.effective_date else None,
            'expiration_date': self.expiration_date.isoformat() if self.expiration_date else None
        }

class HealthProviderConnection(db.Model):
    """Connected health providers (hospitals, clinics, etc.)"""
    __tablename__ = 'health_provider_connections'
    
    id = db.Column(db.Integer, primary_key=True)
    user_id = db.Column(db.Integer, db.ForeignKey('user.id'), nullable=False)
    provider_name = db.Column(db.String(300), nullable=False)
    provider_type = db.Column(db.String(100), nullable=True)  # hospital, clinic, lab, pharmacy
    connection_status = db.Column(db.String(50), default='pending')  # pending, connected, disconnected, error
    last_sync = db.Column(db.DateTime, nullable=True)
    fhir_endpoint = db.Column(db.String(500), nullable=True)  # FHIR server URL if available
    notes = db.Column(db.Text, nullable=True)
    created_at = db.Column(db.DateTime, default=lambda: datetime.now(timezone.utc))
    
    def to_dict(self):
        return {
            'id': self.id,
            'provider_name': self.provider_name,
            'provider_type': self.provider_type,
            'connection_status': self.connection_status,
            'last_sync': self.last_sync.isoformat() if self.last_sync else None,
            'notes': self.notes
        }
