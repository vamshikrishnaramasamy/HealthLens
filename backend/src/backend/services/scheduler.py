import threading
import time
from datetime import datetime, timezone, timedelta
from models import db, User, Medication, DoseTracking, FamilyMember, EmergencyContact
from services.email_service import send_missed_dose_email, EMAIL_ENABLED
from utils import parse_time_slots
import logging

# Configure logging
logging.basicConfig(level=logging.INFO)
logger = logging.getLogger(__name__)

class MedicationScheduler:
    def __init__(self, app=None):
        self.app = app
        self.running = False
        self.thread = None
        self.check_interval = 300  # Check every 5 minutes
        
    def start(self, app=None):
        """Start the background scheduler"""
        if app:
            self.app = app
            
        if not self.running and self.app:
            self.running = True
            self.thread = threading.Thread(target=self._run_scheduler, daemon=True)
            self.thread.start()
            logger.info("Medication scheduler started")
        else:
            logger.error("Cannot start scheduler: Flask app not provided")
    
    def stop(self):
        """Stop the background scheduler"""
        self.running = False
        if self.thread:
            self.thread.join()
        logger.info("Medication scheduler stopped")
    
    def _run_scheduler(self):
        """Main scheduler loop"""
        while self.running:
            try:
                # Run within Flask application context
                with self.app.app_context():
                    self._check_missed_doses()
                time.sleep(self.check_interval)
            except Exception as e:
                logger.error(f"Error in scheduler: {e}")
                time.sleep(60)  # Wait 1 minute before retrying
    
    def _check_missed_doses(self):
        """Check for missed doses and send alerts"""
        try:
            current_time = datetime.now(timezone.utc)
            current_date = current_time.date()
            
            # Get all active users with medications
            users_with_meds = db.session.query(User).join(Medication).filter(
                Medication.active == True
            ).distinct().all()
            
            for user in users_with_meds:
                self._check_user_missed_doses(user, current_time, current_date)
                
        except Exception as e:
            logger.error(f"Error checking missed doses: {e}")
    
    def _check_user_missed_doses(self, user, current_time, current_date):
        """Check missed doses for a specific user"""
        try:
            # Method 1: Check scheduled doses from medications
            medications = Medication.query.filter_by(
                user_id=user.id,
                active=True
            ).all()
            
            for medication in medications:
                self._check_medication_missed_doses(user, medication, current_time, current_date)
            
            # Method 2: Check existing pending dose records that are overdue
            self._check_overdue_dose_records(user, current_time, current_date)
                
        except Exception as e:
            logger.error(f"Error checking missed doses for user {user.id}: {e}")
    
    def _check_overdue_dose_records(self, user, current_time, current_date):
        """Check existing dose records that are overdue"""
        try:
            # Get pending dose records from today and yesterday
            yesterday = current_date - timedelta(days=1)
            
            overdue_doses = DoseTracking.query.filter(
                DoseTracking.user_id == user.id,
                DoseTracking.status == 'pending',
                DoseTracking.dose_date.in_([current_date, yesterday])
            ).all()
            
            for dose_record in overdue_doses:
                # Parse the scheduled time
                scheduled_hour, scheduled_minute = map(int, dose_record.scheduled_time.split(':'))
                scheduled_datetime = datetime.combine(
                    dose_record.dose_date,
                    datetime.min.time().replace(hour=scheduled_hour, minute=scheduled_minute)
                ).replace(tzinfo=timezone.utc)
                
                # Check if this dose is more than 1 hour overdue
                time_diff = current_time - scheduled_datetime
                logger.info(f"Checking overdue dose record: {dose_record.scheduled_time} on {dose_record.dose_date}, diff={time_diff.total_seconds()}s")
                
                if time_diff.total_seconds() >= 1800:  # 30 mins = 1800 seconds
                    # Get medication details
                    medication = Medication.query.get(dose_record.medication_id)
                    if medication:
                        logger.info(f"Found overdue dose: {medication.name} at {dose_record.scheduled_time}")
                        if not self._alert_already_sent(user.id, medication.id, dose_record.scheduled_time, dose_record.dose_date):
                            self._send_missed_dose_alert(user, medication, dose_record.scheduled_time, scheduled_datetime)
                            self._mark_alert_sent(user.id, medication.id, dose_record.scheduled_time, dose_record.dose_date)
                            
        except Exception as e:
            logger.error(f"Error checking overdue dose records for user {user.id}: {e}")
    
    def _check_medication_missed_doses(self, user, medication, current_time, current_date):
        """Check missed doses for a specific medication"""
        try:
            time_slots = parse_time_slots(medication.time_slots)
            logger.info(f"Checking medication {medication.name} for user {user.name}, time slots: {time_slots}")
            
            for time_slot in time_slots:
                # Parse the scheduled time for today
                scheduled_hour, scheduled_minute = map(int, time_slot.split(':'))
                scheduled_datetime = datetime.combine(
                    current_date, 
                    datetime.min.time().replace(hour=scheduled_hour, minute=scheduled_minute)
                ).replace(tzinfo=timezone.utc)
                
                # Check if this dose is more than 1 hour overdue
                time_diff = current_time - scheduled_datetime
                logger.info(f"Time slot {time_slot}: scheduled={scheduled_datetime}, current={current_time}, diff={time_diff.total_seconds()}s")
                
                if time_diff.total_seconds() >= 1800:  # 30 mins = 1800 seconds
                    # Check if dose was taken
                    dose_record = DoseTracking.query.filter_by(
                        user_id=user.id,
                        medication_id=medication.id,
                        scheduled_time=time_slot,
                        dose_date=current_date
                    ).first()
                    
                    logger.info(f"Dose record for {time_slot}: {dose_record}, status: {dose_record.status if dose_record else 'None'}")
                    
                    if not dose_record or dose_record.status != 'taken':
                        # Check if we already sent an alert for this dose
                        if not self._alert_already_sent(user.id, medication.id, time_slot, current_date):
                            self._send_missed_dose_alert(user, medication, time_slot, scheduled_datetime)
                            self._mark_alert_sent(user.id, medication.id, time_slot, current_date)
                        
        except Exception as e:
            logger.error(f"Error checking medication {medication.id} for user {user.id}: {e}")
    
    def _send_missed_dose_alert(self, user, medication, time_slot, scheduled_datetime):
        """Send missed dose alert to family members AND emergency contacts"""
        try:
            # Get confirmed family members
            family_members = FamilyMember.query.filter_by(
                user_id=user.id,
                email_confirmed=True,
                active=True
            ).all()
            
            # Get emergency contacts
            emergency_contacts = EmergencyContact.query.filter_by(
                user_id=user.id,
                active=True
            ).all()
            
            recipients = []
            
            # Add confirmed family members
            for member in family_members:
                if member.email:
                    recipients.append(member.email)
            
            # Add emergency contacts
            for contact in emergency_contacts:
                if contact.email:
                    recipients.append(contact.email)
            
            # Remove duplicates
            recipients = list(set(recipients))
            
            if EMAIL_ENABLED and recipients:
                logger.info(f"Sending missed dose alert for {user.name} - {medication.name} at {time_slot} to {len(recipients)} recipients")
                
                for email in recipients:
                    success = send_missed_dose_email(
                        email,
                        user.name,
                        medication.name,
                        medication.dosage
                    )
                    if success:
                        logger.info(f"Missed dose alert sent to {email}")
                    else:
                        logger.error(f"Failed to send missed dose alert to {email}")
            else:
                logger.info(f"No contacts to notify or email not configured for user {user.id}")
                
        except Exception as e:
            logger.error(f"Error sending missed dose alert: {e}")
    
    def _alert_already_sent(self, user_id, medication_id, time_slot, dose_date):
        """Check if alert was already sent for this dose"""
        # We'll use a simple approach - check if there's a missed dose record
        # In a production system, you might want a separate AlertLog table
        dose_record = DoseTracking.query.filter_by(
            user_id=user_id,
            medication_id=medication_id,
            scheduled_time=time_slot,
            dose_date=dose_date
        ).first()
        
        # If record exists and is marked as missed, alert was already sent
        return dose_record and dose_record.status == 'missed'
    
    def _mark_alert_sent(self, user_id, medication_id, time_slot, dose_date):
        """Mark that alert was sent for this dose"""
        try:
            # Find or create dose record
            dose_record = DoseTracking.query.filter_by(
                user_id=user_id,
                medication_id=medication_id,
                scheduled_time=time_slot,
                dose_date=dose_date
            ).first()
            
            if not dose_record:
                dose_record = DoseTracking(
                    user_id=user_id,
                    medication_id=medication_id,
                    scheduled_time=time_slot,
                    dose_date=dose_date,
                    status='missed'
                )
                db.session.add(dose_record)
            else:
                dose_record.status = 'missed'
            
            db.session.commit()
            
        except Exception as e:
            logger.error(f"Error marking alert as sent: {e}")
            db.session.rollback()

# Global scheduler instance
medication_scheduler = MedicationScheduler()

def start_medication_scheduler(app=None):
    """Start the medication scheduler"""
    medication_scheduler.start(app)

def stop_medication_scheduler():
    """Stop the medication scheduler"""
    medication_scheduler.stop()