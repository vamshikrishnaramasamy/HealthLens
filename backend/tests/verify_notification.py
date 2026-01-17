import sys
import os
# Add src/backend to path
sys.path.append(os.path.join(os.path.dirname(os.path.dirname(os.path.abspath(__file__))), 'src', 'backend'))

from app import app
from models import db, User, EmergencyContact, Medication
from services.scheduler import MedicationScheduler
from datetime import datetime, timedelta, timezone
import json
import logging

# Configure logging to capture scheduler output
logging.basicConfig(level=logging.INFO)

def test_emergency_alert():
    print("\n=== STARTING LIVE VERIFICATION TEST ===")
    with app.app_context():
        # 1. Find a real user with emergency contacts
        # We query for *any* emergency contact to find a valid user
        contact = EmergencyContact.query.filter(EmergencyContact.email.isnot(None)).first()
        
        if not contact:
            print("❌ No emergency contacts with email found in the database.")
            print("   Please add an emergency contact in the app first!")
            return

        user = User.query.get(contact.user_id)
        print(f"✅ Found Active User: {user.name}")
        print(f"✅ Target Emergency Contact: {contact.name} ({contact.email})")

        # 2. Create a TEMPORARY Test Medication for this Real User
        # Scheduled 40 mins ago
        now_utc = datetime.now(timezone.utc)
        past_time = now_utc - timedelta(minutes=40)
        time_slot_str = past_time.strftime("%H:%M")
        
        med = Medication(
            user_id=user.id,
            name="SYSTEM TEST DOSE", # Extremely obvious name
            dosage="0mg",
            frequency="once",
            time_slots=json.dumps([time_slot_str]),
            active=True
        )
        db.session.add(med)
        db.session.commit()
        print(f"✅ Created Temporary Pill: 'SYSTEM TEST DOSE' scheduled at {time_slot_str}")

        # 3. Trigger Scheduler
        print("\n--- Sending Real Email Alert ---")
        scheduler = MedicationScheduler(app)
        scheduler._check_missed_doses()
        
        print("\n--- Check Complete ---")
        
        # 4. Cleanup
        print("Cleaning up temporary test pill...")
        db.session.delete(med)
        db.session.commit()
        print("=== TEST FINISHED ===")

if __name__ == "__main__":
    test_emergency_alert()
