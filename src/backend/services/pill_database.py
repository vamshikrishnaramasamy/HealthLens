# ==================== PILL DATABASE ====================

PILL_DATABASE = {
    'lisinopril_10mg': {
        'name': 'Lisinopril',
        'dosage': '10mg',
        'category': 'ACE Inhibitor',
        'description': 'Blood pressure medication',
        'imprint': 'L10',
        'color': 'white',
        'shape': 'oval',
        'side_effects': 'Dizziness, dry cough, headache',
        'warnings': 'Do not take if pregnant'
    },
    'metformin_500mg': {
        'name': 'Metformin',
        'dosage': '500mg',
        'category': 'Antidiabetic',
        'description': 'Type 2 diabetes medication',
        'imprint': 'M500',
        'color': 'white',
        'shape': 'round',
        'side_effects': 'Nausea, diarrhea, stomach upset',
        'warnings': 'Take with food'
    },
    'atorvastatin_20mg': {
        'name': 'Atorvastatin',
        'dosage': '20mg',
        'category': 'Statin',
        'description': 'Cholesterol medication',
        'imprint': 'A20',
        'color': 'white',
        'shape': 'oval',
        'side_effects': 'Muscle pain, weakness',
        'warnings': 'Avoid grapefruit juice'
    }
}

# Drug interaction database
DRUG_INTERACTIONS = [
    {
        'drug1': 'Warfarin',
        'drug2': 'Aspirin',
        'severity': 'major',
        'description': 'Increased risk of bleeding'
    },
    {
        'drug1': 'Lisinopril',
        'drug2': 'Potassium',
        'severity': 'moderate',
        'description': 'May cause high potassium levels'
    },
    {
        'drug1': 'Metformin',
        'drug2': 'Alcohol',
        'severity': 'moderate',
        'description': 'Increased risk of lactic acidosis'
    }
]

def get_pill_by_id(pill_id):
    """Get pill information by ID"""
    return PILL_DATABASE.get(pill_id)

def search_pills_by_name(name):
    """Search pills by name"""
    results = []
    name_lower = name.lower()
    for pill_id, pill_data in PILL_DATABASE.items():
        if name_lower in pill_data['name'].lower():
            results.append({**pill_data, 'id': pill_id})
    return results

def check_drug_interactions(medications):
    """Check for drug interactions between medications"""
    interactions = []
    
    for i, med1 in enumerate(medications):
        for med2 in medications[i+1:]:
            for interaction in DRUG_INTERACTIONS:
                if ((interaction['drug1'].lower() in med1.lower() and 
                     interaction['drug2'].lower() in med2.lower()) or
                    (interaction['drug2'].lower() in med1.lower() and 
                     interaction['drug1'].lower() in med2.lower())):
                    interactions.append(interaction)
    
    return interactions