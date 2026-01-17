import secrets
import json
from datetime import datetime, timedelta, timezone
from models import db, MedicationLog, DoseTracking, FamilyMedicationLog, FamilyMedication

def generate_confirmation_token():
    """Generate a secure confirmation token"""
    return secrets.token_urlsafe(32)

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

def calculate_family_member_adherence(member_id, days=30):
    """Calculate adherence rate for a family member"""
    start_date = datetime.now(timezone.utc) - timedelta(days=days)
    
    now = datetime.now(timezone.utc)
    total_logs = FamilyMedicationLog.query.filter(
        FamilyMedicationLog.family_member_id == member_id,
        FamilyMedicationLog.scheduled_time >= start_date,
        (FamilyMedicationLog.scheduled_time <= now) | (FamilyMedicationLog.status == 'taken')
    ).count()
    
    taken_logs = FamilyMedicationLog.query.filter(
        FamilyMedicationLog.family_member_id == member_id,
        FamilyMedicationLog.scheduled_time >= start_date,
        FamilyMedicationLog.status == 'taken'
    ).count()
    
    if total_logs == 0:
        return 0
    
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

def is_valid_email(email):
    """Basic email validation"""
    import re
    pattern = r'^[a-zA-Z0-9._%+-]+@[a-zA-Z0-9.-]+\.[a-zA-Z]{2,}$'
    return re.match(pattern, email) is not None

def format_datetime(dt):
    """Format datetime for API responses"""
    if dt:
        return dt.isoformat()
    return None

def parse_time_slots(time_slots_str):
    """Parse time slots from JSON string"""
    try:
        if isinstance(time_slots_str, str):
            return json.loads(time_slots_str)
        return time_slots_str or []
    except (json.JSONDecodeError, TypeError):
        return []

def calculate_user_adherence(user_id, days=30):
    """Calculate adherence rate for a user account"""
    start_date = (datetime.now(timezone.utc) - timedelta(days=days)).date()
    
    # Get dose tracking records
    now = datetime.now(timezone.utc)
    current_date = now.date()
    current_time_str = now.strftime('%H:%M')
    
    total_doses = DoseTracking.query.filter(
        DoseTracking.user_id == user_id,
        DoseTracking.dose_date >= start_date,
        ((DoseTracking.dose_date < current_date) | 
         ((DoseTracking.dose_date == current_date) & (DoseTracking.scheduled_time <= current_time_str)) |
         (DoseTracking.status == 'taken'))
    ).count()
    
    taken_doses = DoseTracking.query.filter(
        DoseTracking.user_id == user_id,
        DoseTracking.dose_date >= start_date,
        DoseTracking.status == 'taken'
    ).count()
    
    # If no dose tracking data, fall back to old MedicationLog
    if total_doses == 0:
        start_datetime = datetime.now(timezone.utc) - timedelta(days=days)
        total_doses = MedicationLog.query.filter(
            MedicationLog.user_id == user_id,
            MedicationLog.scheduled_time >= start_datetime
        ).count()
        
        taken_doses = MedicationLog.query.filter(
            MedicationLog.user_id == user_id,
            MedicationLog.scheduled_time >= start_datetime,
            MedicationLog.status == 'taken'
        ).count()
    
    if total_doses == 0:
        return 0
    
    return round((taken_doses / total_doses * 100), 1)

def format_scheduled_time(time_value):
    """Format scheduled time consistently - handles both datetime and string inputs"""
    if not time_value:
        return 'Not scheduled'
    
    # If it's already a datetime object, format it
    if hasattr(time_value, 'strftime'):
        return time_value.strftime('%I:%M %p')
    
    # Convert to string for processing
    time_str = str(time_value).strip()
    
    # If it's a string in HH:MM format, convert to 12-hour format
    if ':' in time_str:
        try:
            # Parse HH:MM format and convert to 12-hour format
            parts = time_str.split(':')
            hour = int(parts[0])
            minute = int(parts[1]) if len(parts) > 1 else 0
            
            # Validate hour and minute
            if hour < 0 or hour > 23:
                hour = 0
            if minute < 0 or minute > 59:
                minute = 0
                
            if hour == 0:
                return f"12:{minute:02d} AM"
            elif hour < 12:
                return f"{hour}:{minute:02d} AM"
            elif hour == 12:
                return f"12:{minute:02d} PM"
            else:
                return f"{hour-12}:{minute:02d} PM"
        except (ValueError, IndexError):
            # If parsing fails, try to handle as just hour
            try:
                hour = int(time_str)
                if hour < 0 or hour > 23:
                    hour = 0
                if hour == 0:
                    return "12:00 AM"
                elif hour < 12:
                    return f"{hour}:00 AM"
                elif hour == 12:
                    return "12:00 PM"
                else:
                    return f"{hour-12}:00 PM"
            except ValueError:
                return 'Invalid time'
    else:
        # Handle case where only hour is provided (like "8")
        try:
            hour = int(time_str)
            if hour < 0 or hour > 23:
                hour = 0
            if hour == 0:
                return "12:00 AM"
            elif hour < 12:
                return f"{hour}:00 AM"
            elif hour == 12:
                return "12:00 PM"
            else:
                return f"{hour-12}:00 PM"
        except ValueError:
            return 'Invalid time'

def parse_medication_frequency(frequency, medication=None):
    """Parse medication frequency and return daily dose count"""
    if not frequency:
        return 1
    
    frequency = frequency.lower().strip()
    
    # For custom frequency, try to infer from time slots
    if frequency == 'custom' and medication:
        try:
            time_slots = parse_time_slots(medication.time_slots)
            if time_slots and len(time_slots) > 0:
                return len(time_slots)
        except:
            pass
    
    # Common frequency mappings
    frequency_map = {
        # Standard abbreviations
        'qd': 1,      # Once daily
        'od': 1,      # Once daily
        'bid': 2,     # Twice daily
        'tid': 3,     # Three times daily
        'qid': 4,     # Four times daily
        'q4h': 6,     # Every 4 hours (6 times daily)
        'q6h': 4,     # Every 6 hours (4 times daily)
        'q8h': 3,     # Every 8 hours (3 times daily)
        'q12h': 2,    # Every 12 hours (2 times daily)
        
        # Full words
        'once daily': 1,
        'once a day': 1,
        'daily': 1,
        'twice daily': 2,
        'twice a day': 2,
        'three times daily': 3,
        'three times a day': 3,
        'four times daily': 4,
        'four times a day': 4,
        
        # Numbers
        '1x daily': 1,
        '2x daily': 2,
        '3x daily': 3,
        '4x daily': 4,
        '1 time daily': 1,
        '2 times daily': 2,
        '3 times daily': 3,
        '4 times daily': 4,
        
        # As needed - allow high number of doses
        'prn': 24,     
        'as needed': 24,
    }
    
    # Check exact matches first
    if frequency in frequency_map:
        return frequency_map[frequency]
    
    # Try to extract numbers from frequency string
    import re
    
    # Look for patterns like "2 times", "3x", "twice", etc.
    number_words = {
        'once': 1, 'twice': 2, 'thrice': 3,
        'one': 1, 'two': 2, 'three': 3, 'four': 4, 'five': 5, 'six': 6
    }
    
    for word, num in number_words.items():
        if word in frequency:
            return num
    
    # Look for digit patterns
    digit_match = re.search(r'(\d+)', frequency)
    if digit_match:
        num = int(digit_match.group(1))
        # Reasonable limits
        if 1 <= num <= 24:
            return num
    
    # Default to once daily if can't parse
    return 1

def get_medication_time_slots(medication):
    """Get time slots for a medication, generating defaults if needed"""
    try:
        time_slots = parse_time_slots(medication.time_slots)
        if time_slots:
            return time_slots
    except:
        pass
    
    # Generate default time slots based on frequency
    daily_doses = parse_medication_frequency(medication.frequency, medication)
    
    # Default time slots based on frequency
    default_slots = {
        1: ['08:00'],                           # QD - Morning
        2: ['08:00', '20:00'],                  # BID - Morning, Evening
        3: ['08:00', '14:00', '20:00'],         # TID - Morning, Afternoon, Evening
        4: ['08:00', '12:00', '16:00', '20:00'], # QID - Every 4 hours during day
        6: ['06:00', '10:00', '14:00', '18:00', '22:00', '02:00'], # Q4H
        24: [],                                 # PRN - No scheduled times
    }
    
    return default_slots.get(daily_doses, ['08:00'] if daily_doses < 10 else [])