from flask import Blueprint, request, jsonify, current_app, redirect
from models import db, SharedUser, User
from utils import token_required, generate_confirmation_token, is_valid_email
from services import send_caregiver_invitation, EMAIL_ENABLED

sharing_bp = Blueprint('sharing', __name__)

@sharing_bp.route('/caregivers', methods=['GET'])
@token_required
def get_caregivers(current_user):
    """Get all caregivers for the current user"""
    caregivers = SharedUser.query.filter_by(owner_id=current_user.id).all()
    
    result = []
    for caregiver in caregivers:
        result.append({
            'id': caregiver.id,
            'email': caregiver.shared_with_email,
            'permissions': caregiver.permissions,
            'confirmed': caregiver.confirmed,
            'created_at': caregiver.created_at.isoformat()
        })
    
    return jsonify({'caregivers': result})

@sharing_bp.route('/caregivers', methods=['POST'])
@token_required
def add_caregiver(current_user):
    """Add a new caregiver"""
    data = request.get_json()
    
    if not data or not data.get('email'):
        return jsonify({'error': 'Email required'}), 400
    
    email = data['email'].lower().strip()
    
    if not is_valid_email(email):
        return jsonify({'error': 'Invalid email format'}), 400
    
    if email == current_user.email:
        return jsonify({'error': 'Cannot add yourself as caregiver'}), 400
    
    # Check if caregiver already exists
    existing = SharedUser.query.filter_by(
        owner_id=current_user.id,
        shared_with_email=email
    ).first()
    
    if existing:
        return jsonify({'error': 'Caregiver already exists'}), 400
    
    try:
        confirmation_token = generate_confirmation_token()
        
        caregiver = SharedUser(
            owner_id=current_user.id,
            shared_with_email=email,
            permissions=data.get('permissions', 'view'),
            confirmation_token=confirmation_token
        )
        
        db.session.add(caregiver)
        db.session.commit()
        
        # Send invitation email
        if EMAIL_ENABLED:
            # Use production URL
            base_url = "https://healthlens.duckdns.org"
            confirmation_url = f"{base_url}/api/sharing/confirm/{confirmation_token}"
            send_caregiver_invitation(email, current_user.name, confirmation_url)
        
        return jsonify({
            'id': caregiver.id,
            'message': 'Caregiver invitation sent',
            'email_enabled': EMAIL_ENABLED
        }), 201
        
    except Exception as e:
        db.session.rollback()
        return jsonify({'error': str(e)}), 500

@sharing_bp.route('/caregivers/<int:caregiver_id>', methods=['DELETE'])
@token_required
def remove_caregiver(current_user, caregiver_id):
    """Remove a caregiver"""
    caregiver = SharedUser.query.filter_by(
        id=caregiver_id,
        owner_id=current_user.id
    ).first()
    
    if not caregiver:
        return jsonify({'error': 'Caregiver not found'}), 404
    
    try:
        db.session.delete(caregiver)
        db.session.commit()
        return jsonify({'message': 'Caregiver removed'})
    except Exception as e:
        db.session.rollback()
        return jsonify({'error': str(e)}), 500

@sharing_bp.route('/confirm/<token>', methods=['GET'])
def confirm_caregiver(token):
    """Confirm caregiver invitation"""
    caregiver = SharedUser.query.filter_by(confirmation_token=token).first()
    
    if not caregiver:
        return "Invalid confirmation token", 404
    
    if caregiver.confirmed:
        return redirect("https://healthlens.duckdns.org/verified.html?status=already_confirmed")
    
    try:
        caregiver.confirmed = True
        caregiver.confirmation_token = None
        db.session.commit()
        
        return redirect("https://healthlens.duckdns.org/verified.html?status=success")
    except Exception as e:
        db.session.rollback()
        return jsonify({'error': str(e)}), 500

@sharing_bp.route('/shared-with-me', methods=['GET'])
@token_required
def get_shared_with_me(current_user):
    """Get users who have shared their data with me"""
    shared_access = SharedUser.query.filter_by(
        shared_with_email=current_user.email,
        confirmed=True
    ).all()
    
    result = []
    for access in shared_access:
        owner = User.query.get(access.owner_id)
        if owner:
            result.append({
                'id': access.id,
                'owner_name': owner.name,
                'owner_email': owner.email,
                'permissions': access.permissions,
                'created_at': access.created_at.isoformat()
            })
    
    return jsonify({'shared_users': result})