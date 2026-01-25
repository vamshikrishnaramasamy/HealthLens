from flask import Blueprint, request, jsonify
from datetime import datetime, timezone
from models import (
    db, MedicalCondition, Allergy, Surgery, Immunization,
    PharmacyInfo, InsuranceInfo, HealthProviderConnection
)
from utils import token_required

health_records_bp = Blueprint('health_records', __name__)

# ============================================
# MEDICAL CONDITIONS
# ============================================

@health_records_bp.route('/conditions', methods=['GET'])
@token_required
def get_conditions(current_user):
    """Get all medical conditions for user"""
    conditions = MedicalCondition.query.filter_by(user_id=current_user.id).order_by(MedicalCondition.created_at.desc()).all()
    return jsonify({'conditions': [c.to_dict() for c in conditions]})

@health_records_bp.route('/conditions', methods=['POST'])
@token_required
def add_condition(current_user):
    """Add a medical condition"""
    data = request.get_json()
    
    if not data or not data.get('name'):
        return jsonify({'error': 'Condition name is required'}), 400
    
    try:
        condition = MedicalCondition(
            user_id=current_user.id,
            name=data['name'],
            diagnosis_date=datetime.strptime(data['diagnosis_date'], '%Y-%m-%d').date() if data.get('diagnosis_date') else None,
            status=data.get('status', 'active'),
            notes=data.get('notes'),
            icd_code=data.get('icd_code')
        )
        db.session.add(condition)
        db.session.commit()
        
        return jsonify({'condition': condition.to_dict(), 'message': 'Condition added successfully'}), 201
    except Exception as e:
        db.session.rollback()
        return jsonify({'error': str(e)}), 500

@health_records_bp.route('/conditions/<int:condition_id>', methods=['DELETE'])
@token_required
def delete_condition(current_user, condition_id):
    """Delete a medical condition"""
    condition = MedicalCondition.query.filter_by(id=condition_id, user_id=current_user.id).first()
    if not condition:
        return jsonify({'error': 'Condition not found'}), 404
    
    try:
        db.session.delete(condition)
        db.session.commit()
        return jsonify({'message': 'Condition deleted'})
    except Exception as e:
        db.session.rollback()
        return jsonify({'error': str(e)}), 500

# ============================================
# ALLERGIES
# ============================================

@health_records_bp.route('/allergies', methods=['GET'])
@token_required
def get_allergies(current_user):
    """Get all allergies for user"""
    allergies = Allergy.query.filter_by(user_id=current_user.id).order_by(Allergy.severity.desc()).all()
    return jsonify({'allergies': [a.to_dict() for a in allergies]})

@health_records_bp.route('/allergies', methods=['POST'])
@token_required
def add_allergy(current_user):
    """Add an allergy"""
    data = request.get_json()
    
    if not data or not data.get('allergen'):
        return jsonify({'error': 'Allergen is required'}), 400
    
    try:
        allergy = Allergy(
            user_id=current_user.id,
            allergen=data['allergen'],
            reaction=data.get('reaction'),
            severity=data.get('severity', 'moderate'),
            discovered_date=datetime.strptime(data['discovered_date'], '%Y-%m-%d').date() if data.get('discovered_date') else None,
            notes=data.get('notes')
        )
        db.session.add(allergy)
        db.session.commit()
        
        return jsonify({'allergy': allergy.to_dict(), 'message': 'Allergy added successfully'}), 201
    except Exception as e:
        db.session.rollback()
        return jsonify({'error': str(e)}), 500

@health_records_bp.route('/allergies/<int:allergy_id>', methods=['DELETE'])
@token_required
def delete_allergy(current_user, allergy_id):
    """Delete an allergy"""
    allergy = Allergy.query.filter_by(id=allergy_id, user_id=current_user.id).first()
    if not allergy:
        return jsonify({'error': 'Allergy not found'}), 404
    
    try:
        db.session.delete(allergy)
        db.session.commit()
        return jsonify({'message': 'Allergy deleted'})
    except Exception as e:
        db.session.rollback()
        return jsonify({'error': str(e)}), 500

# ============================================
# SURGERIES
# ============================================

@health_records_bp.route('/surgeries', methods=['GET'])
@token_required
def get_surgeries(current_user):
    """Get surgical history"""
    surgeries = Surgery.query.filter_by(user_id=current_user.id).order_by(Surgery.surgery_date.desc()).all()
    return jsonify({'surgeries': [s.to_dict() for s in surgeries]})

@health_records_bp.route('/surgeries', methods=['POST'])
@token_required
def add_surgery(current_user):
    """Add a surgery record"""
    data = request.get_json()
    
    if not data or not data.get('procedure_name'):
        return jsonify({'error': 'Procedure name is required'}), 400
    
    try:
        surgery = Surgery(
            user_id=current_user.id,
            procedure_name=data['procedure_name'],
            surgery_date=datetime.strptime(data['surgery_date'], '%Y-%m-%d').date() if data.get('surgery_date') else None,
            hospital=data.get('hospital'),
            surgeon=data.get('surgeon'),
            notes=data.get('notes')
        )
        db.session.add(surgery)
        db.session.commit()
        
        return jsonify({'surgery': surgery.to_dict(), 'message': 'Surgery record added'}), 201
    except Exception as e:
        db.session.rollback()
        return jsonify({'error': str(e)}), 500

@health_records_bp.route('/surgeries/<int:surgery_id>', methods=['DELETE'])
@token_required
def delete_surgery(current_user, surgery_id):
    """Delete a surgery record"""
    surgery = Surgery.query.filter_by(id=surgery_id, user_id=current_user.id).first()
    if not surgery:
        return jsonify({'error': 'Surgery not found'}), 404
    
    try:
        db.session.delete(surgery)
        db.session.commit()
        return jsonify({'message': 'Surgery record deleted'})
    except Exception as e:
        db.session.rollback()
        return jsonify({'error': str(e)}), 500

# ============================================
# IMMUNIZATIONS
# ============================================

@health_records_bp.route('/immunizations', methods=['GET'])
@token_required
def get_immunizations(current_user):
    """Get immunization records"""
    immunizations = Immunization.query.filter_by(user_id=current_user.id).order_by(Immunization.date_administered.desc()).all()
    return jsonify({'immunizations': [i.to_dict() for i in immunizations]})

@health_records_bp.route('/immunizations', methods=['POST'])
@token_required
def add_immunization(current_user):
    """Add an immunization record"""
    data = request.get_json()
    
    if not data or not data.get('vaccine_name'):
        return jsonify({'error': 'Vaccine name is required'}), 400
    
    try:
        immunization = Immunization(
            user_id=current_user.id,
            vaccine_name=data['vaccine_name'],
            date_administered=datetime.strptime(data['date_administered'], '%Y-%m-%d').date() if data.get('date_administered') else None,
            provider=data.get('provider'),
            lot_number=data.get('lot_number'),
            next_dose_due=datetime.strptime(data['next_dose_due'], '%Y-%m-%d').date() if data.get('next_dose_due') else None,
            notes=data.get('notes')
        )
        db.session.add(immunization)
        db.session.commit()
        
        return jsonify({'immunization': immunization.to_dict(), 'message': 'Immunization added'}), 201
    except Exception as e:
        db.session.rollback()
        return jsonify({'error': str(e)}), 500

@health_records_bp.route('/immunizations/<int:imm_id>', methods=['DELETE'])
@token_required
def delete_immunization(current_user, imm_id):
    """Delete an immunization record"""
    immunization = Immunization.query.filter_by(id=imm_id, user_id=current_user.id).first()
    if not immunization:
        return jsonify({'error': 'Immunization not found'}), 404
    
    try:
        db.session.delete(immunization)
        db.session.commit()
        return jsonify({'message': 'Immunization deleted'})
    except Exception as e:
        db.session.rollback()
        return jsonify({'error': str(e)}), 500

# ============================================
# PHARMACY INFO
# ============================================

@health_records_bp.route('/pharmacy', methods=['GET'])
@token_required
def get_pharmacy(current_user):
    """Get pharmacy information"""
    pharmacy = PharmacyInfo.query.filter_by(user_id=current_user.id).first()
    return jsonify({'pharmacy': pharmacy.to_dict() if pharmacy else None})

@health_records_bp.route('/pharmacy', methods=['POST', 'PUT'])
@token_required
def save_pharmacy(current_user):
    """Save or update pharmacy information"""
    data = request.get_json()
    
    if not data or not data.get('pharmacy_name'):
        return jsonify({'error': 'Pharmacy name is required'}), 400
    
    try:
        pharmacy = PharmacyInfo.query.filter_by(user_id=current_user.id).first()
        
        if pharmacy:
            # Update existing
            pharmacy.pharmacy_name = data['pharmacy_name']
            pharmacy.address = data.get('address')
            pharmacy.phone = data.get('phone')
            pharmacy.fax = data.get('fax')
            pharmacy.email = data.get('email')
            pharmacy.is_mail_order = data.get('is_mail_order', False)
            pharmacy.notes = data.get('notes')
        else:
            # Create new
            pharmacy = PharmacyInfo(
                user_id=current_user.id,
                pharmacy_name=data['pharmacy_name'],
                address=data.get('address'),
                phone=data.get('phone'),
                fax=data.get('fax'),
                email=data.get('email'),
                is_mail_order=data.get('is_mail_order', False),
                notes=data.get('notes')
            )
            db.session.add(pharmacy)
        
        db.session.commit()
        return jsonify({'pharmacy': pharmacy.to_dict(), 'message': 'Pharmacy info saved'}), 200
    except Exception as e:
        db.session.rollback()
        return jsonify({'error': str(e)}), 500

# ============================================
# INSURANCE INFO
# ============================================

@health_records_bp.route('/insurance', methods=['GET'])
@token_required
def get_insurance(current_user):
    """Get all insurance information"""
    insurance = InsuranceInfo.query.filter_by(user_id=current_user.id).order_by(InsuranceInfo.is_primary.desc()).all()
    return jsonify({'insurance': [i.to_dict() for i in insurance]})

@health_records_bp.route('/insurance', methods=['POST'])
@token_required
def add_insurance(current_user):
    """Add insurance information"""
    data = request.get_json()
    
    if not data or not data.get('provider_name'):
        return jsonify({'error': 'Insurance provider name is required'}), 400
    
    try:
        insurance = InsuranceInfo(
            user_id=current_user.id,
            insurance_type=data.get('insurance_type', 'medical'),
            provider_name=data['provider_name'],
            plan_name=data.get('plan_name'),
            member_id=data.get('member_id'),
            group_number=data.get('group_number'),
            bin_number=data.get('bin_number'),
            pcn=data.get('pcn'),
            phone=data.get('phone'),
            is_primary=data.get('is_primary', True),
            effective_date=datetime.strptime(data['effective_date'], '%Y-%m-%d').date() if data.get('effective_date') else None,
            expiration_date=datetime.strptime(data['expiration_date'], '%Y-%m-%d').date() if data.get('expiration_date') else None
        )
        db.session.add(insurance)
        db.session.commit()
        
        return jsonify({'insurance': insurance.to_dict(), 'message': 'Insurance added'}), 201
    except Exception as e:
        db.session.rollback()
        return jsonify({'error': str(e)}), 500

@health_records_bp.route('/insurance/<int:insurance_id>', methods=['DELETE'])
@token_required
def delete_insurance(current_user, insurance_id):
    """Delete insurance info"""
    insurance = InsuranceInfo.query.filter_by(id=insurance_id, user_id=current_user.id).first()
    if not insurance:
        return jsonify({'error': 'Insurance not found'}), 404
    
    try:
        db.session.delete(insurance)
        db.session.commit()
        return jsonify({'message': 'Insurance deleted'})
    except Exception as e:
        db.session.rollback()
        return jsonify({'error': str(e)}), 500

# ============================================
# HEALTH PROVIDER CONNECTIONS
# ============================================

@health_records_bp.route('/providers', methods=['GET'])
@token_required
def get_providers(current_user):
    """Get connected health providers"""
    providers = HealthProviderConnection.query.filter_by(user_id=current_user.id).all()
    return jsonify({'providers': [p.to_dict() for p in providers]})

@health_records_bp.route('/providers', methods=['POST'])
@token_required
def add_provider(current_user):
    """Connect to a health provider (simulated)"""
    data = request.get_json()
    
    if not data or not data.get('provider_name'):
        return jsonify({'error': 'Provider name is required'}), 400
    
    try:
        # Check if already connected
        existing = HealthProviderConnection.query.filter_by(
            user_id=current_user.id,
            provider_name=data['provider_name']
        ).first()
        
        if existing:
            return jsonify({'error': 'Already connected to this provider'}), 400
        
        provider = HealthProviderConnection(
            user_id=current_user.id,
            provider_name=data['provider_name'],
            provider_type=data.get('provider_type', 'hospital'),
            connection_status='pending',  # In reality, this would trigger OAuth flow
            notes=data.get('notes')
        )
        db.session.add(provider)
        db.session.commit()
        
        # Simulate connection success after a moment (in real app, this would be async)
        provider.connection_status = 'connected'
        provider.last_sync = datetime.now(timezone.utc)
        db.session.commit()
        
        return jsonify({
            'provider': provider.to_dict(),
            'message': f'Connected to {data["provider_name"]} successfully'
        }), 201
    except Exception as e:
        db.session.rollback()
        return jsonify({'error': str(e)}), 500

@health_records_bp.route('/providers/<int:provider_id>/sync', methods=['POST'])
@token_required
def sync_provider(current_user, provider_id):
    """Sync data from a health provider (simulated)"""
    provider = HealthProviderConnection.query.filter_by(id=provider_id, user_id=current_user.id).first()
    if not provider:
        return jsonify({'error': 'Provider not found'}), 404
    
    try:
        # Simulate sync
        provider.last_sync = datetime.now(timezone.utc)
        provider.connection_status = 'connected'
        db.session.commit()
        
        return jsonify({
            'provider': provider.to_dict(),
            'message': 'Sync completed successfully',
            'records_synced': 0  # In real implementation, this would show actual count
        })
    except Exception as e:
        db.session.rollback()
        return jsonify({'error': str(e)}), 500

@health_records_bp.route('/providers/<int:provider_id>', methods=['DELETE'])
@token_required
def disconnect_provider(current_user, provider_id):
    """Disconnect from a health provider"""
    provider = HealthProviderConnection.query.filter_by(id=provider_id, user_id=current_user.id).first()
    if not provider:
        return jsonify({'error': 'Provider not found'}), 404
    
    try:
        db.session.delete(provider)
        db.session.commit()
        return jsonify({'message': 'Disconnected from provider'})
    except Exception as e:
        db.session.rollback()
        return jsonify({'error': str(e)}), 500

# ============================================
# SUMMARY / EXPORT
# ============================================

@health_records_bp.route('/summary', methods=['GET'])
@token_required
def get_health_summary(current_user):
    """Get complete health summary"""
    conditions = MedicalCondition.query.filter_by(user_id=current_user.id).all()
    allergies = Allergy.query.filter_by(user_id=current_user.id).all()
    surgeries = Surgery.query.filter_by(user_id=current_user.id).all()
    immunizations = Immunization.query.filter_by(user_id=current_user.id).all()
    pharmacy = PharmacyInfo.query.filter_by(user_id=current_user.id).first()
    insurance = InsuranceInfo.query.filter_by(user_id=current_user.id).all()
    providers = HealthProviderConnection.query.filter_by(user_id=current_user.id).all()
    
    return jsonify({
        'conditions': [c.to_dict() for c in conditions],
        'allergies': [a.to_dict() for a in allergies],
        'surgeries': [s.to_dict() for s in surgeries],
        'immunizations': [i.to_dict() for i in immunizations],
        'pharmacy': pharmacy.to_dict() if pharmacy else None,
        'insurance': [i.to_dict() for i in insurance],
        'providers': [p.to_dict() for p in providers],
        'counts': {
            'conditions': len(conditions),
            'allergies': len(allergies),
            'surgeries': len(surgeries),
            'immunizations': len(immunizations),
            'insurance_plans': len(insurance),
            'connected_providers': len([p for p in providers if p.connection_status == 'connected'])
        }
    })
