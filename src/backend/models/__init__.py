from flask_sqlalchemy import SQLAlchemy

# Initialize SQLAlchemy
db = SQLAlchemy()

# Import all models
from .user import User, SharedUser
from .medication import Medication, MedicationLog, DoseTracking, DrugInteraction
from .family import FamilyMember, FamilyMedication, FamilyMedicationLog

# Export all models
__all__ = [
    'db',
    'User', 'SharedUser',
    'Medication', 'MedicationLog', 'DoseTracking', 'DrugInteraction',
    'FamilyMember', 'FamilyMedication', 'FamilyMedicationLog'
]