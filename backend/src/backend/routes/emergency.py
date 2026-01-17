from flask import Blueprint, request, jsonify, current_app
from models import db, EmergencyContact, FamilyMember
from utils import token_required

emergency_bp = Blueprint('emergency', __name__)

@emergency_bp.route('/contacts', methods=['GET'])
@token_required
def get_contacts(current_user):
    """Get all emergency contacts"""
    contacts = EmergencyContact.query.filter_by(
        user_id=current_user.id,
        active=True
    ).order_by(EmergencyContact.name).all()
    
    contacts_data = []
    for c in contacts:
        contacts_data.append({
            'id': c.id,
            'name': c.name,
            'email': c.email,
            'phone': c.phone,
            'relationship': c.relationship,
            'source': c.source
        })
        
    return jsonify({'contacts': contacts_data})

@emergency_bp.route('/contacts', methods=['POST'])
@token_required
def add_contact(current_user):
    """Add a new emergency contact"""
    data = request.get_json()
    
    if not data or not data.get('name'):
        return jsonify({'error': 'Name is required'}), 400
    
    # Check if duplicate email
    if data.get('email'):
        existing = EmergencyContact.query.filter_by(
            user_id=current_user.id,
            email=data['email'],
            active=True
        ).first()
        if existing:
            return jsonify({'error': 'Contact with this email already exists'}), 400
            
    contact = EmergencyContact(
        user_id=current_user.id,
        name=data['name'],
        email=data.get('email'),
        phone=data.get('phone'),
        relationship=data.get('relationship'),
        source=data.get('source', 'manual')
    )
    
    db.session.add(contact)
    db.session.commit()
    
    return jsonify({
        'message': 'Contact added successfully',
        'contact': {
            'id': contact.id,
            'name': contact.name,
            'email': contact.email,
            'phone': contact.phone,
            'relationship': contact.relationship,
            'source': contact.source
        }
    }), 201

@emergency_bp.route('/contacts/<int:contact_id>', methods=['DELETE'])
@token_required
def delete_contact(current_user, contact_id):
    """Remove an emergency contact"""
    contact = EmergencyContact.query.filter_by(
        id=contact_id,
        user_id=current_user.id
    ).first()
    
    if not contact:
        return jsonify({'error': 'Contact not found'}), 404
        
    db.session.delete(contact)
    db.session.commit()
    
    return jsonify({'message': 'Contact removed successfully'})
