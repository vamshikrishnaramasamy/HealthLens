from flask import Blueprint, request, jsonify, current_app, redirect
import os
import json
from datetime import datetime, timedelta, timezone
from models import db, FamilyMember, FamilyMedication, FamilyMedicationLog, User, Medication, DoseTracking, MedicationLog
from utils import token_required, generate_confirmation_token, calculate_family_member_adherence, create_family_medication_logs, is_valid_email, calculate_streak, calculate_user_adherence, format_scheduled_time
from services import send_confirmation_email, EMAIL_ENABLED

family_bp = Blueprint('family', __name__)

@family_bp.route('/members', methods=['GET'])
@token_required
def get_family_members(current_user):
    """Get all family members for user"""
    members = FamilyMember.query.filter_by(user_id=current_user.id, active=True).all()
    
    result = []
    for member in members:
        # Look up the actual user account by email
        linked_user = User.query.filter_by(email=member.email).first()
        
        # Only show real stats if connection is completed AND email is confirmed
        if linked_user and member.connection_completed and member.email_confirmed:
            # Get medication count from the actual user's account
            med_count = Medication.query.filter_by(
                user_id=linked_user.id, 
                active=True
            ).count()
            
            # Calculate adherence from actual user's data
            adherence = calculate_user_adherence(linked_user.id)
        else:
            # Show placeholder data if not fully connected/confirmed
            med_count = 0
            adherence = 0
        
        result.append({
            'id': member.id,
            'name': member.name,
            'age': member.age,
            'relationship': member.relationship,
            'avatar': member.avatar,
            'email': member.email,
            'email_confirmed': member.email_confirmed,
            'connection_completed': member.connection_completed,
            'has_user_account': linked_user is not None,
            'medication_count': med_count,
            'adherence_rate': adherence
        })
    
    return jsonify({'family_members': result})

@family_bp.route('/members', methods=['POST'])
@token_required
def add_family_member(current_user):
    """Add a new family member"""
    data = request.get_json()
    
    if not data or not data.get('name') or not data.get('email') or not data.get('relationship') or not data.get('access_code'):
        return jsonify({'error': 'Name, email, relationship, and access code are required'}), 400
    
    email = data['email'].lower().strip()
    access_code = data['access_code'].strip().upper()
    
    if not is_valid_email(email):
        return jsonify({'error': 'Invalid email format'}), 400
    
    # Check if family member already exists
    existing = FamilyMember.query.filter_by(
        user_id=current_user.id,
        email=email,
        active=True
    ).first()
    
    if existing:
        # If the connection was never completed, allow re-adding (delete the old one first)
        if not existing.connection_completed:
            try:
                db.session.delete(existing)
                db.session.commit()
            except Exception as e:
                db.session.rollback()
                return jsonify({'error': 'Failed to cleanup incomplete family member'}), 500
        else:
            return jsonify({'error': 'Family member with this email already exists'}), 400
    
    # Find the user account by email
    target_user = User.query.filter_by(email=email).first()
    
    if not target_user:
        return jsonify({'error': 'This person does not have a Health Lens account yet. They must create an account first.'}), 404
    
    # Validate access code
    if not target_user.access_code:
        return jsonify({'error': 'This person has not generated an access code yet. Ask them to generate one in their Profile.'}), 400
    
    if target_user.access_code != access_code:
        return jsonify({'error': 'Invalid access code. Please check the code and try again.'}), 400
    
    # Check if access code is expired
    if target_user.access_code_expires:
        now = datetime.now(timezone.utc)
        expires = target_user.access_code_expires
        
        if expires.tzinfo is None:
            expires = expires.replace(tzinfo=timezone.utc)
        
        if expires < now:
            return jsonify({'error': 'Access code has expired. Ask them to generate a new one.'}), 400
    
    try:
        # Generate confirmation token for email verification
        confirmation_token = generate_confirmation_token()
        
        # Create member - connection is completed if access code was provided and valid
        member = FamilyMember(
            user_id=current_user.id,
            name=data['name'],
            email=email,
            age=data.get('age'),
            relationship=data['relationship'],
            avatar=data.get('avatar', '👤'),
            confirmation_token=confirmation_token,
            email_confirmed=False,  # Will be set to True when they click the email link
            connection_completed=bool(access_code)  # True if access code was provided
        )
        
        db.session.add(member)

        # Create reciprocal member for target user (add current user to their family)
        # This ensures bidirectional visibility
        reciprocal = FamilyMember.query.filter_by(
            user_id=target_user.id,
            email=current_user.email,
            active=True
        ).first()

        if not reciprocal:
            print(f"DEBUG: Creating reciprocal family connection for {target_user.email}")
            reciprocal = FamilyMember(
                user_id=target_user.id,
                name=current_user.name,
                email=current_user.email,
                age=0, # Default/Unknown
                relationship="Caregiver",
                avatar="🛡️",
                confirmation_token=None,
                email_confirmed=True, # Implicitly confirmed
                connection_completed=True
            )
            db.session.add(reciprocal)

        db.session.commit()
        
        # Send confirmation email
        email_sent = False
        base_url = "https://healthlens.duckdns.org"
        confirmation_url = f"{base_url}/api/family/confirm/{confirmation_token}"
        
        if EMAIL_ENABLED:
            email_sent = send_confirmation_email(email, data['name'], confirmation_url)
            
            # If email failed to send, auto-confirm in dev mode
            if not email_sent:
                print(f"[!] Email failed, auto-confirming family member {member.name} for dev mode")
                member.email_confirmed = True
                db.session.commit()
        else:
            # If email not configured, auto-confirm for dev mode
            print(f"[!] Email not configured, auto-confirming family member {member.name} for dev mode")
            member.email_confirmed = True
            db.session.commit()
        
        if access_code:
            message = 'Family member added successfully!' if member.email_confirmed else 'Family member added successfully! They will see full stats once they confirm their email.'
        else:
            message = 'Family member added.' if member.email_confirmed else 'Family member added. Confirmation email sent.'
        
        return jsonify({
            'id': member.id,
            'message': message,
            'email_sent': email_sent,
            'email_confirmed': member.email_confirmed,
            'confirmation_url': confirmation_url if not member.email_confirmed else None,
            'connection_completed': member.connection_completed
        }), 201
        
    except Exception as e:
        db.session.rollback()
        return jsonify({'error': str(e)}), 500

@family_bp.route('/members/<int:member_id>', methods=['GET'])
@token_required
def get_family_member_details(current_user, member_id):
    """Get detailed info for a family member"""
    member = FamilyMember.query.filter_by(
        id=member_id, 
        user_id=current_user.id
    ).first()
    
    if not member:
        return jsonify({'error': 'Family member not found'}), 404
    
    # Look up the actual user account by email
    linked_user = User.query.filter_by(email=member.email).first()
    
    # Only show real data if connection is completed AND email is confirmed
    if linked_user and member.connection_completed and member.email_confirmed:
        # Get medications from the actual user's account
        medications = Medication.query.filter_by(
            user_id=linked_user.id,
            active=True
        ).all()
        
        meds_list = []
        for med in medications:
            # Get today's dose tracking for this medication
            today = datetime.now(timezone.utc).date()
            
            med_doses_today = DoseTracking.query.filter(
                DoseTracking.user_id == linked_user.id,
                DoseTracking.medication_id == med.id,
                DoseTracking.dose_date == today
            ).all()
            
            # If no dose tracking, fall back to medication logs (only for active medications)
            if not med_doses_today:
                today_start = datetime.now(timezone.utc).replace(hour=0, minute=0, second=0, microsecond=0)
                today_end = today_start + timedelta(days=1)
                
                med_doses_today = MedicationLog.query.filter(
                    MedicationLog.user_id == linked_user.id,
                    MedicationLog.medication_id == med.id,
                    MedicationLog.scheduled_time >= today_start,
                    MedicationLog.scheduled_time < today_end
                ).join(Medication, MedicationLog.medication_id == Medication.id).filter(
                    Medication.active == True
                ).all()
            
            taken_today = sum(1 for dose in med_doses_today if dose.status == 'taken')
            total_today = len(med_doses_today)
            
            meds_list.append({
                'id': med.id,
                'name': med.name,
                'dosage': med.dosage,
                'frequency': med.frequency,
                'time_slots': json.loads(med.time_slots) if med.time_slots else [],
                'instructions': med.instructions,
                'taken_today': taken_today,
                'total_today': total_today,
                'completion_rate': round((taken_today / total_today * 100), 1) if total_today > 0 else 0,
                'source': 'user_account'
            })
        
        # Get today's schedule from user's dose tracking (only active medications)
        today = datetime.now(timezone.utc).date()
        today_doses = DoseTracking.query.filter(
            DoseTracking.user_id == linked_user.id,
            DoseTracking.dose_date == today
        ).join(Medication, DoseTracking.medication_id == Medication.id).filter(
            Medication.active == True
        ).all()
        
        schedule = []
        for dose in today_doses:
            medication = Medication.query.filter_by(id=dose.medication_id, active=True).first()
            if medication:
                schedule.append({
                    'log_id': dose.id,
                    'medication': medication.name,
                    'dosage': medication.dosage,
                    'scheduled_time': format_scheduled_time(dose.scheduled_time),
                    'status': dose.status,
                    'source': 'user_account'
                })
        
        adherence_rate = calculate_user_adherence(linked_user.id)
        
    else:
        # Fallback to family medication system
        medications = FamilyMedication.query.filter_by(
            family_member_id=member.id,
            active=True
        ).all()
        
        meds_list = []
        for med in medications:
            # Get today's logs for this medication
            today_start = datetime.now(timezone.utc).replace(hour=0, minute=0, second=0, microsecond=0)
            today_end = today_start + timedelta(days=1)
            
            med_logs_today = FamilyMedicationLog.query.filter(
                FamilyMedicationLog.family_medication_id == med.id,
                FamilyMedicationLog.scheduled_time >= today_start,
                FamilyMedicationLog.scheduled_time < today_end
            ).all()
            
            taken_today = sum(1 for log in med_logs_today if log.status == 'taken')
            total_today = len(med_logs_today)
            
            meds_list.append({
                'id': med.id,
                'name': med.name,
                'dosage': med.dosage,
                'frequency': med.frequency,
                'time_slots': json.loads(med.time_slots) if med.time_slots else [],
                'instructions': med.instructions,
                'taken_today': taken_today,
                'total_today': total_today,
                'completion_rate': round((taken_today / total_today * 100), 1) if total_today > 0 else 0,
                'source': 'family_system'
            })
        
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
                    'scheduled_time': format_scheduled_time(log.scheduled_time),
                    'status': log.status,
                    'source': 'family_system'
                })
        
        adherence_rate = calculate_family_member_adherence(member.id)
    
    return jsonify({
        'id': member.id,
        'name': member.name,
        'age': member.age,
        'relationship': member.relationship,
        'avatar': member.avatar,
        'email': member.email,
        'email_confirmed': member.email_confirmed,
        'has_user_account': linked_user is not None,
        'medications': meds_list,
        'today_schedule': schedule,
        'adherence_rate': adherence_rate
    })


@family_bp.route('/medications', methods=['POST'])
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

@family_bp.route('/medications/<int:med_id>', methods=['DELETE'])
@token_required
def delete_family_medication(current_user, med_id):
    """Delete a family medication"""
    medication = FamilyMedication.query.get(med_id)
    
    if not medication:
        return jsonify({'error': 'Medication not found'}), 404
    
    # Verify the medication belongs to a family member of the current user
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

@family_bp.route('/confirm/<token>', methods=['GET'])
def confirm_family_member(token):
    """Confirm family member email"""
    print(f"DEBUG: Attempting to confirm with token={token}")
    
    member = FamilyMember.query.filter_by(confirmation_token=token).first()
    
    if not member:
        print(f"DEBUG: No member found with confirmation_token={token}")
        # Check all members to see what tokens exist
        all_members = FamilyMember.query.filter(FamilyMember.confirmation_token.isnot(None)).all()
        print(f"DEBUG: Found {len(all_members)} members with confirmation tokens")
        for m in all_members:
            print(f"DEBUG: Member {m.name} has token={m.confirmation_token}")
        return jsonify({'error': 'Invalid confirmation token'}), 404
    
    print(f"DEBUG: Found member {member.name}, email_confirmed={member.email_confirmed}")
    
    if member.email_confirmed:
        return redirect("https://healthlens.duckdns.org/verified.html?status=already_confirmed")
    
    try:
        member.email_confirmed = True
        member.confirmation_token = None
        db.session.commit()
        
        print(f"DEBUG: Email confirmed successfully for {member.name}")
        return redirect("https://healthlens.duckdns.org/verified.html?status=success")
    except Exception as e:
        print(f"ERROR: Failed to confirm email: {e}")
        db.session.rollback()
        return jsonify({'error': str(e)}), 500

@family_bp.route('/members/<int:member_id>/confirm', methods=['POST'])
@token_required
def manual_confirm_member(current_user, member_id):
    """Manually confirm a family member (for development/testing)"""
    member = FamilyMember.query.filter_by(
        id=member_id,
        user_id=current_user.id
    ).first()
    
    if not member:
        return jsonify({'error': 'Family member not found'}), 404
    
    if member.email_confirmed:
        return jsonify({'message': 'Already confirmed', 'email_confirmed': True})
    
    try:
        member.email_confirmed = True
        member.confirmation_token = None
        db.session.commit()
        
        return jsonify({
            'message': 'Family member confirmed successfully',
            'email_confirmed': True
        })
    except Exception as e:
        db.session.rollback()
        return jsonify({'error': str(e)}), 500

@family_bp.route('/members/<int:member_id>', methods=['DELETE'])
@token_required
def delete_family_member(current_user, member_id):
    """Delete a family member"""
    try:
        member = FamilyMember.query.filter_by(
            id=member_id,
            user_id=current_user.id
        ).first()
        
        if not member:
            return jsonify({'error': 'Family member not found'}), 404
            
        db.session.delete(member)
        db.session.commit()
        
        return jsonify({'message': 'Family member removed successfully'})
        
    except Exception as e:
        db.session.rollback()
        return jsonify({'error': str(e)}), 500

@family_bp.route('/members/<int:member_id>/resend-confirmation', methods=['POST'])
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
    
    try:
        if not member.confirmation_token:
            member.confirmation_token = generate_confirmation_token()
            db.session.commit()
        
        if EMAIL_ENABLED:
            base_url = "https://healthlens.duckdns.org"
            confirmation_url = f"{base_url}/api/family/confirm/{member.confirmation_token}"
            send_confirmation_email(member.email, member.name, confirmation_url)
            return jsonify({'message': 'Confirmation email sent'})
        else:
            return jsonify({'message': 'Email service not configured'}), 500
            
    except Exception as e:
        db.session.rollback()
        return jsonify({'error': str(e)}), 500
@family_bp.route('/complete-connection', methods=['POST'])
@token_required
def complete_family_connection(current_user):
    """Complete family member connection using access code (for members added without access code initially)"""
    try:
        data = request.get_json()
        
        if not data or not data.get('member_id') or not data.get('access_code'):
            return jsonify({'error': 'Member ID and access code required'}), 400
        
        print(f"DEBUG: Attempting to complete connection for member_id={data.get('member_id')}, access_code={data.get('access_code')}")
        
        # Find the family member
        member = FamilyMember.query.filter_by(
            id=data['member_id'],
            user_id=current_user.id,
            active=True
        ).first()
        
        if not member:
            print(f"DEBUG: Family member not found with id={data['member_id']}")
            return jsonify({'error': 'Family member not found'}), 404
        
        print(f"DEBUG: Found member: {member.name}, email={member.email}, email_confirmed={member.email_confirmed}, connection_completed={member.connection_completed}")
        
        if member.connection_completed:
            return jsonify({'error': 'Connection already completed'}), 400
        
        # Find the user account by email
        target_user = User.query.filter_by(email=member.email).first()
        
        if not target_user:
            print(f"DEBUG: No user account found for email={member.email}")
            return jsonify({'error': 'This person does not have a Health Lens account yet. They must create an account first before you can add them to your family network.'}), 404
        
        print(f"DEBUG: Found target user: {target_user.name}, has_access_code={target_user.access_code is not None}")
        
        # Validate access code
        if not target_user.access_code:
            return jsonify({'error': 'This person has not generated an access code yet. Ask them to go to their Profile page and generate an access code to share with you.'}), 400
        
        if target_user.access_code != data['access_code']:
            print(f"DEBUG: Access code mismatch. Expected={target_user.access_code}, Got={data['access_code']}")
            return jsonify({'error': 'Invalid access code. Please check the code and try again.'}), 400
        
        # Check if access code is expired
        if target_user.access_code_expires:
            # Make sure both datetimes are timezone-aware for comparison
            now = datetime.now(timezone.utc)
            expires = target_user.access_code_expires
            
            # If expires doesn't have timezone info, assume it's UTC
            if expires.tzinfo is None:
                expires = expires.replace(tzinfo=timezone.utc)
            
            if expires < now:
                return jsonify({'error': 'Access code has expired'}), 400
        
        # Complete the connection
        member.connection_completed = True
        
        # Create reciprocal member for target user (add current user to their family)
        reciprocal = FamilyMember.query.filter_by(
            user_id=target_user.id,
            email=current_user.email,
            active=True
        ).first()

        if not reciprocal:
            print(f"DEBUG: Creating reciprocal family connection for {target_user.email}")
            reciprocal = FamilyMember(
                user_id=target_user.id,
                name=current_user.name,
                email=current_user.email,
                age=0,
                relationship="Caregiver",
                avatar="🛡️",
                confirmation_token=None,
                email_confirmed=True,
                connection_completed=True
            )
            db.session.add(reciprocal)

        db.session.commit()
        
        print(f"DEBUG: Connection completed successfully for member {member.name}")
        
        return jsonify({
            'message': 'Family connection completed successfully! Stats will be visible once they confirm their email.',
            'member': {
                'id': member.id,
                'name': member.name,
                'email': member.email,
                'connection_completed': True
            }
        })
        
    except Exception as e:
        print(f"ERROR in complete_family_connection: {e}")
        import traceback
        traceback.print_exc()
        db.session.rollback()
        return jsonify({'error': f'Server error: {str(e)}'}), 500

@family_bp.route('/reminders/today', methods=['GET'])
@token_required
def get_family_reminders(current_user):
    """Get today's family medication reminders"""
    today_start = datetime.now(timezone.utc).replace(hour=0, minute=0, second=0, microsecond=0)
    today_end = today_start + timedelta(days=1)
    
    # Get all family members
    family_members = FamilyMember.query.filter_by(user_id=current_user.id, active=True).all()
    
    reminders = []
    for member in family_members:
        # Get today's medication logs for this member
        logs = FamilyMedicationLog.query.filter(
            FamilyMedicationLog.family_member_id == member.id,
            FamilyMedicationLog.scheduled_time >= today_start,
            FamilyMedicationLog.scheduled_time < today_end
        ).all()
        
        for log in logs:
            medication = FamilyMedication.query.get(log.family_medication_id)
            if medication:
                reminders.append({
                    'id': log.id,
                    'member_name': member.name,
                    'member_id': member.id,
                    'medication_name': medication.name,
                    'dosage': medication.dosage,
                    'scheduled_time': format_scheduled_time(log.scheduled_time),
                    'status': log.status,
                    'type': 'family'
                })
    
    return jsonify({'reminders': reminders})

@family_bp.route('/reminders/<int:log_id>/taken', methods=['POST'])
@token_required
def mark_reminder_taken(current_user, log_id):
    """Mark a family medication reminder as taken"""
    try:
        # Find the medication log
        log = FamilyMedicationLog.query.get(log_id)
        
        if not log:
            return jsonify({'error': 'Reminder not found'}), 404
        
        # Verify the log belongs to a family member of the current user
        member = FamilyMember.query.filter_by(
            id=log.family_member_id,
            user_id=current_user.id
        ).first()
        
        if not member:
            return jsonify({'error': 'Unauthorized'}), 403
        
        # Mark as taken
        log.status = 'taken'
        log.taken_at = datetime.now(timezone.utc)
        
        db.session.commit()
        
        return jsonify({
            'message': 'Reminder marked as taken',
            'log_id': log_id,
            'status': 'taken'
        })
        
    except Exception as e:
        print(f"Error marking reminder as taken: {e}")
        import traceback
        traceback.print_exc()
        db.session.rollback()
        return jsonify({'error': f'Database error: {str(e)}'}), 500
