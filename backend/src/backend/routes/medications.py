from flask import Blueprint, request, jsonify, current_app
import json
from datetime import datetime, timezone, timedelta
from models import db, Medication, MedicationLog, DoseTracking
from utils import token_required, format_datetime, parse_time_slots, calculate_streak

medications_bp = Blueprint('medications', __name__)

def create_dose_tracking_records(medication, days_ahead=7):
    """Create dose tracking records for a medication"""
    try:
        time_slots = parse_time_slots(medication.time_slots)
        start_date = datetime.now(timezone.utc).date()
        
        for day_offset in range(days_ahead):
            dose_date = start_date + timedelta(days=day_offset)
            
            for time_slot in time_slots:
                # Check if record already exists
                existing = DoseTracking.query.filter_by(
                    user_id=medication.user_id,
                    medication_id=medication.id,
                    scheduled_time=time_slot,
                    dose_date=dose_date
                ).first()
                
                if not existing:
                    dose_record = DoseTracking(
                        user_id=medication.user_id,
                        medication_id=medication.id,
                        scheduled_time=time_slot,
                        dose_date=dose_date,
                        status='pending'
                    )
                    db.session.add(dose_record)
        
        db.session.commit()
        print(f"[OK] Created dose tracking records for {medication.name}")
        
    except Exception as e:
        print(f"[X] Error creating dose tracking records: {e}")
        db.session.rollback()

def ensure_dose_tracking_for_all_medications(user_id):
    """Ensure all active medications have dose tracking records"""
    try:
        medications = Medication.query.filter_by(user_id=user_id, active=True).all()
        
        for medication in medications:
            create_dose_tracking_records(medication)
            
    except Exception as e:
        print(f"[X] Error ensuring dose tracking: {e}")

@medications_bp.route('', methods=['GET'])
@token_required
def get_medications(current_user):
    """Get all medications for the current user"""
    medications = Medication.query.filter_by(user_id=current_user.id, active=True).all()
    
    # Ensure dose tracking records exist for all medications
    ensure_dose_tracking_for_all_medications(current_user.id)
    
    meds_list = [{
        'id': med.id,
        'name': med.name,
        'dosage': med.dosage,
        'frequency': med.frequency,
        'time_slots': med.time_slots,  # Return as-is (JSON string), frontend will parse it
        'instructions': med.instructions,
        'side_effects': med.side_effects,
        'start_date': format_datetime(med.start_date),
        'end_date': format_datetime(med.end_date)
    } for med in medications]
    
    return jsonify({
        'medications': meds_list
    })

@medications_bp.route('', methods=['POST'])
@token_required
def add_medication(current_user):
    """Add a new medication"""
    data = request.get_json()
    
    if not data or not data.get('name') or not data.get('dosage'):
        return jsonify({'error': 'Name and dosage required'}), 400
    
    try:
        # Generate appropriate time slots based on frequency if not provided
        frequency = data.get('frequency', 'daily')
        time_slots = data.get('time_slots')
        
        if not time_slots:
            # Generate default time slots based on frequency
            from utils import parse_medication_frequency
            daily_doses = parse_medication_frequency(frequency)
            
            # Default time slots based on frequency
            default_slots = {
                1: ['08:00'],                           # QD - Morning
                2: ['08:00', '20:00'],                  # BID - Morning, Evening
                3: ['08:00', '14:00', '20:00'],         # TID - Morning, Afternoon, Evening
                4: ['08:00', '12:00', '16:00', '20:00'], # QID - Every 4 hours during day
                6: ['06:00', '10:00', '14:00', '18:00', '22:00', '02:00'], # Q4H
                24: [],                                 # PRN - No scheduled times
            }
            
            time_slots = json.dumps(default_slots.get(daily_doses, ['08:00'] if daily_doses < 10 else []))
        
        medication = Medication(
            user_id=current_user.id,
            name=data['name'],
            dosage=data['dosage'],
            frequency=frequency,
            time_slots=time_slots,
            instructions=data.get('instructions'),
            side_effects=data.get('side_effects')
        )
        
        db.session.add(medication)
        db.session.commit()
        
        # Create dose tracking records for the next 7 days
        create_dose_tracking_records(medication)
        
        return jsonify({
            'id': medication.id,
            'message': 'Medication added successfully'
        }), 201
        
    except Exception as e:
        db.session.rollback()
        return jsonify({'error': str(e)}), 500

@medications_bp.route('/<int:med_id>', methods=['DELETE'])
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

@medications_bp.route('/dose-taken', methods=['POST'])
@token_required
def mark_dose_taken(current_user):
    """Mark a medication dose as taken"""
    data = request.get_json()
    medication_id = data.get('medication_id')
    dose_time = data.get('dose_time')
    taken_at = data.get('taken_at')
    
    print(f"DEBUG DOSE-TAKEN: User {current_user.name}, med_id={medication_id}, dose_time={dose_time}, taken_at={taken_at}")
    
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
        
        # Get medication frequency to check daily dose limit
        from utils import parse_medication_frequency
        daily_doses = parse_medication_frequency(medication.frequency, medication)
        
        # Check how many doses already taken today
        doses_taken_today = DoseTracking.query.filter(
            DoseTracking.user_id == current_user.id,
            DoseTracking.medication_id == medication_id,
            DoseTracking.dose_date == dose_date,
            DoseTracking.status == 'taken'
        ).count()
        
        # Check if dose already recorded for this time today
        existing_dose = DoseTracking.query.filter_by(
            user_id=current_user.id,
            medication_id=medication_id,
            scheduled_time=dose_time,
            dose_date=dose_date
        ).first()
        
        if existing_dose:
            if existing_dose.status == 'taken':
                return jsonify({'error': 'Dose already marked as taken for this time'}), 400
            existing_dose.taken_at = taken_datetime
            existing_dose.status = 'taken'
        else:
            # Check if this is a valid scheduled time for this medication
            from utils import get_medication_time_slots
            valid_times = get_medication_time_slots(medication)
            
            # Allow flexible dosing - users can take medication at any time
            # This supports "Take Now" functionality and real-world medication timing needs
            is_valid_time = True
            
            # Optional: Log when doses are taken far from schedule for monitoring
            if dose_time not in valid_times:
                try:
                    dose_hour, dose_minute = map(int, dose_time.split(':'))
                    dose_minutes = dose_hour * 60 + dose_minute
                    
                    closest_time_diff = float('inf')
                    closest_scheduled_time = None
                    
                    for valid_time in valid_times:
                        valid_hour, valid_minute = map(int, valid_time.split(':'))
                        valid_minutes = valid_hour * 60 + valid_minute
                        
                        # Calculate time difference
                        time_diff = abs(dose_minutes - valid_minutes)
                        # Handle day boundary (e.g., 23:00 vs 01:00)
                        time_diff = min(time_diff, 1440 - time_diff)  # 1440 = 24 hours in minutes
                        
                        if time_diff < closest_time_diff:
                            closest_time_diff = time_diff
                            closest_scheduled_time = valid_time
                    
                    # Log if dose is taken more than 2 hours from any scheduled time (for monitoring)
                    if closest_time_diff > 120:  # More than 2 hours
                        hours = closest_time_diff // 60
                        minutes = closest_time_diff % 60
                        print(f"INFO: {medication.name} dose taken at {dose_time}, {hours}h {minutes}m from nearest scheduled time ({closest_scheduled_time})")
                except:
                    pass  # If time parsing fails, just continue
            
            # Check if we've reached the daily dose limit
            if doses_taken_today >= daily_doses:
                return jsonify({
                    'error': f'Daily dose limit reached. {medication.name} is prescribed {daily_doses} time(s) per day.'
                }), 400
            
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
        print(f"DEBUG DOSE-TAKEN SUCCESS: Dose recorded for date={dose_date}, time={dose_time}")
        return jsonify({'message': 'Dose marked as taken', 'taken_at': taken_at})
        
    except Exception as e:
        db.session.rollback()
        return jsonify({'error': str(e)}), 500

@medications_bp.route('/missed-dose-alert', methods=['POST'])
@token_required
def send_missed_dose_alert(current_user):
    """Send missed dose alert to family members"""
    from models import FamilyMember
    from services import send_missed_dose_email, EMAIL_ENABLED
    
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

@medications_bp.route('/taken-today', methods=['GET'])
@token_required
def get_taken_today(current_user):
    """Get medications taken today"""
    date_str = request.args.get('date')
    if not date_str:
        # Use UTC date to match how doses are stored
        date_str = datetime.now(timezone.utc).strftime('%Y-%m-%d')
    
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

@medications_bp.route('/doses-today', methods=['GET'])
@token_required
def get_doses_today(current_user):
    """Get detailed dose information for today"""
    from utils import parse_medication_frequency, get_medication_time_slots
    
    date_str = request.args.get('date')
    if not date_str:
        # Use UTC date to match how doses are stored (from iOS timestamps)
        date_str = datetime.now(timezone.utc).strftime('%Y-%m-%d')
    
    try:
        target_date = datetime.strptime(date_str, '%Y-%m-%d').date()
        
        # Get all active medications
        medications = Medication.query.filter_by(
            user_id=current_user.id,
            active=True
        ).all()
        
        medication_doses = {}
        
        for med in medications:
            # Get expected doses for this medication
            daily_doses = parse_medication_frequency(med.frequency, med)
            time_slots = get_medication_time_slots(med)
            
            # Get actual dose records for today
            taken_doses = DoseTracking.query.filter(
                DoseTracking.user_id == current_user.id,
                DoseTracking.medication_id == med.id,
                DoseTracking.dose_date == target_date,
                DoseTracking.status == 'taken'
            ).all()
            
            # Create dose status for each time slot
            dose_status = []
            for i, time_slot in enumerate(time_slots[:daily_doses]):  # Limit to expected doses
                taken_dose = next((d for d in taken_doses if d.scheduled_time == time_slot), None)
                dose_status.append({
                    'dose_number': i + 1,
                    'scheduled_time': time_slot,
                    'taken': taken_dose is not None,
                    'taken_at': taken_dose.taken_at.isoformat() if taken_dose and taken_dose.taken_at else None
                })
            
            medication_doses[med.id] = {
                'medication_id': med.id,
                'name': med.name,
                'frequency': med.frequency,
                'daily_doses': daily_doses,
                'doses_taken': len(taken_doses),
                'dose_status': dose_status,
                'completion_rate': round((len(taken_doses) / daily_doses * 100), 1) if daily_doses > 0 else 0
            }
        
        return jsonify({
            'date': date_str,
            'medications': medication_doses
        })
        
    except Exception as e:
        return jsonify({'error': str(e)}), 500



@medications_bp.route('/ensure-tracking', methods=['POST'])
@token_required
def ensure_tracking(current_user):
    """Ensure all medications have proper dose tracking records"""
    try:
        ensure_dose_tracking_for_all_medications(current_user.id)
        return jsonify({'message': 'Dose tracking records ensured for all medications'})
    except Exception as e:
        return jsonify({'error': str(e)}), 500

@medications_bp.route('/missed-doses', methods=['GET'])
@token_required
def get_missed_doses(current_user):
    """Get missed doses for the current user"""
    try:
        # Get missed doses from today and yesterday
        today = datetime.now(timezone.utc).date()
        yesterday = today - timedelta(days=1)
        
        # Query with better error handling
        missed_doses = DoseTracking.query.filter(
            DoseTracking.user_id == current_user.id,
            DoseTracking.status == 'missed',
            DoseTracking.dose_date.in_([today, yesterday])
        ).join(Medication, DoseTracking.medication_id == Medication.id).filter(
            Medication.active == True
        ).all()
        
        missed_list = []
        for dose in missed_doses:
            try:
                missed_list.append({
                    'id': dose.id,
                    'medication_id': dose.medication_id,
                    'medication_name': dose.medication.name if dose.medication else 'Unknown',
                    'dosage': dose.medication.dosage if dose.medication else 'Unknown',
                    'scheduled_time': dose.scheduled_time,
                    'dose_date': dose.dose_date.isoformat(),
                    'created_at': dose.created_at.isoformat() if dose.created_at else None
                })
            except Exception as dose_error:
                print(f"Error processing dose {dose.id}: {dose_error}")
                continue
        
        return jsonify({
            'missed_doses': missed_list,
            'count': len(missed_list)
        })
        
    except Exception as e:
        print(f"Error in get_missed_doses: {e}")
        import traceback
        traceback.print_exc()
        return jsonify({'error': f'Database error: {str(e)}'}), 500

@medications_bp.route('/daily-maintenance', methods=['POST'])
@token_required
def daily_maintenance(current_user):
    """Create dose tracking records for tomorrow (daily maintenance)"""
    try:
        medications = Medication.query.filter_by(user_id=current_user.id, active=True).all()
        tomorrow = datetime.now(timezone.utc).date() + timedelta(days=1)
        
        records_created = 0
        
        for medication in medications:
            time_slots = parse_time_slots(medication.time_slots)
            
            for time_slot in time_slots:
                # Check if record already exists for tomorrow
                existing = DoseTracking.query.filter_by(
                    user_id=current_user.id,
                    medication_id=medication.id,
                    scheduled_time=time_slot,
                    dose_date=tomorrow
                ).first()
                
                if not existing:
                    dose_record = DoseTracking(
                        user_id=current_user.id,
                        medication_id=medication.id,
                        scheduled_time=time_slot,
                        dose_date=tomorrow,
                        status='pending'
                    )
                    db.session.add(dose_record)
                    records_created += 1
        
        if records_created > 0:
            db.session.commit()
        
        return jsonify({
            'message': f'Created {records_created} dose tracking records for tomorrow',
            'records_created': records_created,
            'date': tomorrow.isoformat()
        })
        
    except Exception as e:
        db.session.rollback()
        return jsonify({'error': str(e)}), 500