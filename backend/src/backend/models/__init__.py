from flask_sqlalchemy import SQLAlchemy

# Initialize SQLAlchemy
db = SQLAlchemy()

# Import all models
from .user import User, SharedUser
from .medication import Medication, MedicationLog, DoseTracking, DrugInteraction
from .family import FamilyMember, FamilyMedication, FamilyMedicationLog
from .emergency_contact import EmergencyContact
from .nutrition import NutritionEntry
# Health records temporarily disabled - needs proper DB migration
# from .health_records import (
#     MedicalCondition, Allergy, Surgery, Immunization,
#     PharmacyInfo, InsuranceInfo, HealthProviderConnection
# )

# Export all models
__all__ = [
    'db',
    'User', 'SharedUser',
    'Medication', 'MedicationLog', 'DoseTracking', 'DrugInteraction',
    'FamilyMember', 'FamilyMedication', 'FamilyMedicationLog',
    'EmergencyContact',
    'NutritionEntry',
    # 'MedicalCondition', 'Allergy', 'Surgery', 'Immunization',
    # 'PharmacyInfo', 'InsuranceInfo', 'HealthProviderConnection'
]