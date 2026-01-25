from flask import Blueprint, request, jsonify
from datetime import datetime, timedelta, timezone
from models import db, MedicationLog, DoseTracking, FamilyMember, FamilyMedicationLog, User
from utils import token_required, calculate_streak, calculate_family_member_adherence, calculate_user_adherence

stats_bp = Blueprint('stats', __name__)

@stats_bp.route('/adherence', methods=['GET'])
@token_required
def get_adherence_stats(current_user):
    """Calculate medication adherence rate for user and family"""
    days = int(request.args.get('days', 30))
    start_date = (datetime.now(timezone.utc) - timedelta(days=days)).date()
    
    # === USER STATS ===
    today = datetime.now(timezone.utc).date()
    
    # === USER STATS ===
    now = datetime.now(timezone.utc)
    current_date = now.date()
    current_time_str = now.strftime('%H:%M')
    
    # Count ALL dose tracking records in the date range
    # This includes: past dates, today's past times, and any taken doses
    all_records = DoseTracking.query.filter(
        DoseTracking.user_id == current_user.id,
        DoseTracking.dose_date >= start_date,
        DoseTracking.dose_date <= current_date
    ).all()
    
    # Filter to only count doses that are "due" (scheduled time has passed or taken)
    total_doses = 0
    taken_doses = 0
    
    for record in all_records:
        is_past_date = record.dose_date < current_date
        is_taken = record.status == 'taken'
        
        # For today, check if the scheduled time has passed (using simple hour comparison)
        is_past_time = False
        if record.dose_date == current_date and record.scheduled_time:
            try:
                scheduled_hour = int(record.scheduled_time.split(':')[0])
                current_hour = now.hour
                # Give 8 hour buffer for timezone differences
                is_past_time = scheduled_hour <= (current_hour + 8) % 24
            except:
                is_past_time = True
        
        # Count this dose if it's from a past date, past time today, or was taken
        if is_past_date or is_past_time or is_taken:
            total_doses += 1
            if is_taken:
                taken_doses += 1
    
    print(f"DEBUG STATS: User {current_user.name} - total_doses={total_doses}, taken_doses={taken_doses}")
    
    user_adherence_rate = (taken_doses / total_doses * 100) if total_doses > 0 else 0
    user_streak = calculate_streak(current_user.id)
    
    # === FAMILY STATS ===
    family_members = FamilyMember.query.filter_by(
        user_id=current_user.id, 
        active=True,
        email_confirmed=True
    ).all()
    
    family_stats = []
    total_family_doses = 0
    total_family_taken = 0
    
    for member in family_members:
        # Look up the actual user account by email
        linked_user = User.query.filter_by(email=member.email).first()
        
        if linked_user:
            # Get stats from the actual user's account
            member_adherence = calculate_user_adherence(linked_user.id, days)
            
            # Get detailed stats from user's dose tracking
            start_date_obj = (datetime.now(timezone.utc) - timedelta(days=days)).date()
            member_total = DoseTracking.query.filter(
                DoseTracking.user_id == linked_user.id,
                DoseTracking.dose_date >= start_date_obj,
                ((DoseTracking.dose_date < current_date) | 
                 ((DoseTracking.dose_date == current_date) & (DoseTracking.scheduled_time <= current_time_str)) |
                 (DoseTracking.status == 'taken'))
            ).count()
            
            member_taken = DoseTracking.query.filter(
                DoseTracking.user_id == linked_user.id,
                DoseTracking.dose_date >= start_date_obj,
                DoseTracking.status == 'taken'
            ).count()
            
            # If no dose tracking, fall back to medication logs
            if member_total == 0:
                start_datetime = datetime.now(timezone.utc) - timedelta(days=days)
                member_total = MedicationLog.query.filter(
                    MedicationLog.user_id == linked_user.id,
                    MedicationLog.scheduled_time >= start_datetime
                ).count()
                
                member_taken = MedicationLog.query.filter(
                    MedicationLog.user_id == linked_user.id,
                    MedicationLog.scheduled_time >= start_datetime,
                    MedicationLog.status == 'taken'
                ).count()
        else:
            # Fallback to family medication system
            member_adherence = calculate_family_member_adherence(member.id, days)
            
            start_datetime = datetime.now(timezone.utc) - timedelta(days=days)
            member_total = FamilyMedicationLog.query.filter(
                FamilyMedicationLog.family_member_id == member.id,
                FamilyMedicationLog.scheduled_time >= start_datetime
            ).count()
            
            member_taken = FamilyMedicationLog.query.filter(
                FamilyMedicationLog.family_member_id == member.id,
                FamilyMedicationLog.scheduled_time >= start_datetime,
                FamilyMedicationLog.status == 'taken'
            ).count()
        
        total_family_doses += member_total
        total_family_taken += member_taken
        
        family_stats.append({
            'id': member.id,
            'name': member.name,
            'relationship': member.relationship,
            'adherence_rate': member_adherence,
            'total_doses': member_total,
            'taken_doses': member_taken,
            'missed_doses': member_total - member_taken,
            'has_user_account': linked_user is not None
        })
    
    # Calculate overall family adherence
    family_adherence_rate = (total_family_taken / total_family_doses * 100) if total_family_doses > 0 else 0
    
    # === COMBINED STATS ===
    combined_total = total_doses + total_family_doses
    combined_taken = taken_doses + total_family_taken
    combined_adherence = (combined_taken / combined_total * 100) if combined_total > 0 else 0
    
    return jsonify({
        # User stats
        'user': {
            'adherence_rate': round(user_adherence_rate, 1),
            'total_doses': total_doses,
            'taken_doses': taken_doses,
            'missed_doses': total_doses - taken_doses,
            'current_streak': user_streak
        },
        # Family stats
        'family': {
            'adherence_rate': round(family_adherence_rate, 1),
            'total_doses': total_family_doses,
            'taken_doses': total_family_taken,
            'missed_doses': total_family_doses - total_family_taken,
            'members': family_stats
        },
        # Combined stats
        'combined': {
            'adherence_rate': round(combined_adherence, 1),
            'total_doses': combined_total,
            'taken_doses': combined_taken,
            'missed_doses': combined_total - combined_taken
        },
        # Legacy format for backward compatibility
        'adherence_rate': round(combined_adherence, 1),
        'total_doses': combined_total,
        'taken_doses': combined_taken,
        'missed_doses': combined_total - combined_taken,
        'current_streak': user_streak
    })

@stats_bp.route('/family-overview', methods=['GET'])
@token_required
def get_family_overview(current_user):
    """Get comprehensive family medication overview"""
    family_members = FamilyMember.query.filter_by(
        user_id=current_user.id, 
        active=True
    ).all()
    
    overview = []
    for member in family_members:
        # Get medications count
        med_count = db.session.query(FamilyMedication).filter_by(
            family_member_id=member.id,
            active=True
        ).count()
        
        # Get today's schedule
        today_start = datetime.now(timezone.utc).replace(hour=0, minute=0, second=0, microsecond=0)
        today_end = today_start + timedelta(days=1)
        
        today_logs = FamilyMedicationLog.query.filter(
            FamilyMedicationLog.family_member_id == member.id,
            FamilyMedicationLog.scheduled_time >= today_start,
            FamilyMedicationLog.scheduled_time < today_end
        ).all()
        
        taken_today = sum(1 for log in today_logs if log.status == 'taken')
        total_today = len(today_logs)
        
        # Calculate adherence
        adherence = calculate_family_member_adherence(member.id)
        
        overview.append({
            'id': member.id,
            'name': member.name,
            'relationship': member.relationship,
            'avatar': member.avatar,
            'email_confirmed': member.email_confirmed,
            'medication_count': med_count,
            'adherence_rate': adherence,
            'today_taken': taken_today,
            'today_total': total_today,
            'today_percentage': round((taken_today / total_today * 100), 1) if total_today > 0 else 0
        })
    
    return jsonify({
        'family_overview': overview,
        'total_members': len(family_members),
        'confirmed_members': sum(1 for m in family_members if m.email_confirmed)
    })