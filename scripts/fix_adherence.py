#!/usr/bin/env python3
"""
Script to fix adherence calculation by creating missing dose tracking records
"""

import os
import sys
from datetime import datetime, timezone, timedelta

# Add the project root to Python path
project_root = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
backend_path = os.path.join(project_root, 'src', 'backend')
sys.path.insert(0, backend_path)

from app import create_app
from models import db, Medication, DoseTracking, User
from utils import parse_time_slots

def create_dose_tracking_records(medication, days_back=7, days_ahead=7):
    """Create dose tracking records for a medication"""
    try:
        time_slots = parse_time_slots(medication.time_slots)
        start_date = datetime.now(timezone.utc).date() - timedelta(days=days_back)
        total_days = days_back + days_ahead
        
        created_count = 0
        
        for day_offset in range(total_days):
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
                    created_count += 1
        
        if created_count > 0:
            db.session.commit()
            print(f"✅ Created {created_count} dose tracking records for {medication.name}")
        else:
            print(f"ℹ️  No new records needed for {medication.name}")
        
        return created_count
        
    except Exception as e:
        print(f"❌ Error creating dose tracking records for {medication.name}: {e}")
        db.session.rollback()
        return 0

def fix_adherence_for_all_users():
    """Fix adherence calculation for all users"""
    print("🔧 Fixing adherence calculation...")
    print("=" * 50)
    
    users = User.query.all()
    total_records_created = 0
    
    for user in users:
        print(f"\n👤 Processing user: {user.name} ({user.email})")
        
        medications = Medication.query.filter_by(user_id=user.id, active=True).all()
        
        if not medications:
            print(f"   No active medications found")
            continue
        
        user_records_created = 0
        for medication in medications:
            records_created = create_dose_tracking_records(medication)
            user_records_created += records_created
        
        total_records_created += user_records_created
        print(f"   Created {user_records_created} dose tracking records")
    
    print(f"\n🎉 Fix completed!")
    print(f"📊 Total dose tracking records created: {total_records_created}")
    
    # Show summary statistics
    print(f"\n📈 Current database statistics:")
    total_users = User.query.count()
    total_medications = Medication.query.filter_by(active=True).count()
    total_dose_records = DoseTracking.query.count()
    
    print(f"   Users: {total_users}")
    print(f"   Active medications: {total_medications}")
    print(f"   Dose tracking records: {total_dose_records}")

def show_adherence_preview():
    """Show a preview of adherence calculations"""
    print(f"\n📊 Adherence Preview:")
    print("-" * 30)
    
    users = User.query.all()
    
    for user in users:
        # Calculate adherence using the same logic as the API
        from datetime import timedelta
        start_date = (datetime.now(timezone.utc) - timedelta(days=30)).date()
        
        total_doses = DoseTracking.query.filter(
            DoseTracking.user_id == user.id,
            DoseTracking.dose_date >= start_date
        ).count()
        
        taken_doses = DoseTracking.query.filter(
            DoseTracking.user_id == user.id,
            DoseTracking.dose_date >= start_date,
            DoseTracking.status == 'taken'
        ).count()
        
        adherence_rate = (taken_doses / total_doses * 100) if total_doses > 0 else 0
        
        print(f"👤 {user.name}")
        print(f"   Total doses (30 days): {total_doses}")
        print(f"   Taken doses: {taken_doses}")
        print(f"   Adherence rate: {adherence_rate:.1f}%")
        print()

if __name__ == "__main__":
    app = create_app()
    
    with app.app_context():
        print("🏥 Health Lens Adherence Fix")
        print("=" * 40)
        
        try:
            fix_adherence_for_all_users()
            show_adherence_preview()
            
        except Exception as e:
            print(f"❌ Error during fix: {e}")
            import traceback
            traceback.print_exc()