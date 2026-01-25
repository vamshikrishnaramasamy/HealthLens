from flask import Blueprint, request, jsonify
import base64
import io
from PIL import Image
from services import identify_pill_with_gemini, analyze_prescription_with_gemini, check_drug_interactions, analyze_food_with_gemini
from models import Medication
from utils import token_required

scanner_bp = Blueprint('scanner', __name__)

@scanner_bp.route('/pill', methods=['POST'])
@token_required
def scan_pill(current_user):
    """Scan and identify a pill using AI"""
    print(f"[?] Pill scan request from user: {current_user.email}")
    
    data = request.get_json()
    
    if not data or not data.get('image'):
        print("[X] No image data provided")
        return jsonify({'error': 'Image data required'}), 400
    
    try:
        # Decode base64 image
        image_data = data['image']
        if ',' in image_data:
            image_data = image_data.split(',')[1]
        
        image_bytes = base64.b64decode(image_data)
        print(f"[IMG] Image decoded, size: {len(image_bytes)} bytes")
        
        # Validate image
        try:
            img = Image.open(io.BytesIO(image_bytes))
            img.verify()
            print(f"[OK] Image validated: {img.format} {img.size if hasattr(img, 'size') else 'unknown size'}")
        except Exception as e:
            print(f"[X] Invalid image format: {e}")
            return jsonify({'error': 'Invalid image format'}), 400
        
        # Identify pill with AI
        print("[AI] Starting AI identification...")
        result = identify_pill_with_gemini(image_bytes)
        print(f"[*] AI result: {result}")
        
        # Check for drug interactions with current medications
        user_medications = Medication.query.filter_by(user_id=current_user.id, active=True).all()
        med_names = [med.name for med in user_medications]
        
        if result['pill']['name'] != 'Unknown Medication':
            med_names.append(result['pill']['name'])
        
        interactions = check_drug_interactions(med_names)
        result['interactions'] = interactions
        
        print(f"[OUT] Returning result: {result}")
        return jsonify(result)
        
    except Exception as e:
        print(f"[X] Scan error: {e}")
        return jsonify({'error': f'Scan failed: {str(e)}'}), 500

@scanner_bp.route('/pill-by-name', methods=['POST'])
@token_required
def scan_pill_by_name(current_user):
    """Search for pill information by name using AI"""
    print(f"[?] Pill name search request from user: {current_user.email}")
    
    data = request.get_json()
    
    if not data or not data.get('pill_name'):
        print("[X] No pill name provided")
        return jsonify({'error': 'Pill name required'}), 400
    
    try:
        pill_name = data['pill_name'].strip()
        print(f"[MED] Searching for: {pill_name}")
        
        # Use AI to get pill information by name
        from services import get_pill_info_by_name
        result = get_pill_info_by_name(pill_name)
        print(f"[*] AI result: {result}")
        
        # Check for drug interactions with current medications
        user_medications = Medication.query.filter_by(user_id=current_user.id, active=True).all()
        med_names = [med.name for med in user_medications]
        
        if result['pill']['name'] != 'Unknown Medication':
            med_names.append(result['pill']['name'])
        
        interactions = check_drug_interactions(med_names)
        result['interactions'] = interactions
        
        print(f"[OUT] Returning result: {result}")
        return jsonify(result)
        
    except Exception as e:
        print(f"[X] Search error: {e}")
        return jsonify({'error': f'Search failed: {str(e)}'}), 500

@scanner_bp.route('/prescription', methods=['POST'])
@token_required
def scan_prescription(current_user):
    """Scan and analyze a prescription using AI"""
    print(f"[RX] Prescription scan request from user: {current_user.email}")
    
    data = request.get_json()
    
    if not data or not data.get('image'):
        print("[X] No image data provided")
        return jsonify({'error': 'Image data required'}), 400
    
    try:
        # Decode base64 image
        image_data = data['image']
        if ',' in image_data:
            image_data = image_data.split(',')[1]
        
        image_bytes = base64.b64decode(image_data)
        print(f"[IMG] Image decoded, size: {len(image_bytes)} bytes")
        
        # Validate image
        try:
            img = Image.open(io.BytesIO(image_bytes))
            img.verify()
            print(f"[OK] Image validated: {img.format} {img.size if hasattr(img, 'size') else 'unknown size'}")
        except Exception as e:
            print(f"[X] Invalid image format: {e}")
            return jsonify({'error': 'Invalid image format'}), 400
        
        # Analyze prescription with AI
        print("[?] Starting prescription analysis...")
        medications = analyze_prescription_with_gemini(image_bytes)
        print(f"[*] Analysis complete: found {len(medications)} medications")
        
        # Add selection status to each medication
        for med in medications:
            med['selected'] = True  # Default to selected
        
        result = {
            'medications': medications,
            'count': len(medications)
        }
        
        print(f"[OUT] Returning result: {result}")
        return jsonify(result)
        
    except Exception as e:
        print(f"[X] Prescription scan failed: {str(e)}")
        return jsonify({'error': f'Prescription scan failed: {str(e)}'}), 500


@scanner_bp.route('/food', methods=['POST'])
@token_required
def scan_food(current_user):
    """Scan food and get detailed nutrition information using AI"""
    print(f"[FOOD] Food scan request from user: {current_user.email}")
    
    data = request.get_json()
    
    if not data or not data.get('image'):
        print("[X] No image data provided")
        return jsonify({'error': 'Image data required'}), 400
    
    try:
        # Decode base64 image
        image_data = data['image']
        if ',' in image_data:
            image_data = image_data.split(',')[1]
        
        image_bytes = base64.b64decode(image_data)
        print(f"[IMG] Image decoded, size: {len(image_bytes)} bytes")
        
        # Validate image
        try:
            img = Image.open(io.BytesIO(image_bytes))
            img.verify()
            print(f"[OK] Image validated: {img.format} {img.size if hasattr(img, 'size') else 'unknown size'}")
        except Exception as e:
            print(f"[X] Invalid image format: {e}")
            return jsonify({'error': 'Invalid image format'}), 400
        
        # Analyze food with AI
        print("[AI] Starting food nutrition analysis...")
        result = analyze_food_with_gemini(image_bytes)
        print(f"[*] Analysis complete: {result.get('food', {}).get('food_name', 'Unknown')}")
        
        print(f"[OUT] Returning result: {result}")
        return jsonify(result)
        
    except Exception as e:
        print(f"[X] Food scan failed: {str(e)}")
        return jsonify({'error': f'Food scan failed: {str(e)}'}), 500

