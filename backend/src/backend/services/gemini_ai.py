try:
    import google.generativeai as genai
except (ImportError, TypeError) as e:
    print(f"⚠️ Gemini AI library load failed: {e}")
    genai = None
import base64
import json
import os
from services.pill_database import PILL_DATABASE, check_drug_interactions

# Initialize Gemini API
GEMINI_API_KEY = os.environ.get('GEMINI_API_KEY', '')
GEMINI_ENABLED = False

if GEMINI_API_KEY and genai:
    try:
        genai.configure(api_key=GEMINI_API_KEY)
        # Try available model names in order of preference
        # Use the exact same model as in the backup that was working
        model = genai.GenerativeModel('gemini-2.5-flash')
        print(f"[OK] Using Gemini model: gemini-2.5-flash")
        
        if model:
            GEMINI_ENABLED = True
            print("[OK] Gemini AI initialized successfully")
        else:
            print("[X] No Gemini models available")
            model = None
    except Exception as e:
        print(f"[!] Gemini API not initialized: {e}")
        print("[!] Running in demo mode")
        model = None
else:
    print("[!] GEMINI_API_KEY not set - running in demo mode")
    model = None

def identify_pill_with_gemini(image_bytes):
    """Identify a pill using Gemini AI"""
    print(f"[AI] identify_pill_with_gemini called, GEMINI_ENABLED: {GEMINI_ENABLED}, model: {model is not None}")
    
    if not GEMINI_ENABLED or not model:
        print("[!] Running in demo mode - Gemini AI not available")
        
        # Demo mode - return varied sample data based on image size
        import random
        demo_pills = [
            {
                'name': 'Demo Pill - Lisinopril',
                'dosage': '10mg',
                'category': 'ACE Inhibitor',
                'description': 'Blood pressure medication (Demo Mode)',
                'imprint': 'L10',
                'color': 'White',
                'shape': 'Round'
            },
            {
                'name': 'Demo Pill - Metformin',
                'dosage': '500mg',
                'category': 'Diabetes Medication',
                'description': 'Blood sugar control (Demo Mode)',
                'imprint': 'M500',
                'color': 'White',
                'shape': 'Oval'
            },
            {
                'name': 'Demo Pill - Aspirin',
                'dosage': '81mg',
                'category': 'Pain Reliever',
                'description': 'Low-dose aspirin (Demo Mode)',
                'imprint': 'A81',
                'color': 'White',
                'shape': 'Round'
            }
        ]
        
        # Select a random demo pill
        selected_pill = random.choice(demo_pills)
        print(f"[DEMO] Demo mode returning: {selected_pill['name']}")
        
        return {
            'pill': {
                **selected_pill,
                'side_effects': 'Consult your pharmacist or doctor',
                'warnings': 'Always follow prescribed dosage'
            },
            'confidence': 0.85,
            'interactions': [],
            'diagnostics': {
                'method': 'Demo Mode',
                'note': 'Set GEMINI_API_KEY environment variable for real AI identification'
            }
        }
    
    try:
        # Convert image bytes to base64
        image_b64 = base64.b64encode(image_bytes).decode('utf-8')
        
        prompt = """
        Analyze this pill image and identify the medication. Look at the imprint, color, shape, and size.
        
        Return a JSON response with:
        {
            "name": "medication name",
            "dosage": "strength",
            "category": "drug category", 
            "description": "brief description",
            "imprint": "text on pill",
            "color": "pill color",
            "shape": "pill shape",
            "confidence": 0.85
        }
        
        Only return JSON, no other text.
        """
        
        # Create the image part for Gemini (keep it simple like before)
        image_part = {
            "mime_type": "image/jpeg",
            "data": image_b64
        }
        
        response = model.generate_content([prompt, image_part])
        
        # Parse the JSON response
        try:
            # Clean the response text (remove markdown formatting if present)
            response_text = response.text.strip()
            if response_text.startswith('```json'):
                response_text = response_text.replace('```json', '').replace('```', '').strip()
            elif response_text.startswith('```'):
                response_text = response_text.replace('```', '').strip()
            
            result = json.loads(response_text)
            print(f"[OK] AI identified: {result.get('name', 'Unknown')} with confidence {result.get('confidence', 0)}")
            
        except json.JSONDecodeError as e:
            print(f"[!] JSON parsing failed, trying to extract from text response")
            print(f"Raw response: {response.text}")
            
            # Try to extract information from non-JSON response
            response_lower = response.text.lower()
            
            # Look for common medication names in the response
            common_meds = ['aspirin', 'tylenol', 'ibuprofen', 'acetaminophen', 'lisinopril', 'metformin', 'atorvastatin', 'amlodipine', 'metoprolol', 'omeprazole']
            found_med = None
            
            for med in common_meds:
                if med in response_lower:
                    found_med = med.title()
                    break
            
            result = {
                'name': found_med or 'Unknown Medication',
                'dosage': 'See packaging',
                'category': 'Medication',
                'description': 'AI could not provide structured response',
                'imprint': 'See pill',
                'color': 'Unknown',
                'shape': 'Unknown',
                'confidence': 0.4 if found_med else 0.2
            }
        
        # Add additional information
        pill_data = None
        for pill_id, data in PILL_DATABASE.items():
            if data['name'].lower() in result.get('name', '').lower():
                pill_data = data
                break
        
        if pill_data:
            result.update({
                'side_effects': pill_data.get('side_effects', ''),
                'warnings': pill_data.get('warnings', '')
            })
        else:
            result.update({
                'side_effects': 'Consult your pharmacist or doctor',
                'warnings': 'Always follow prescribed dosage'
            })
        
        return {
            'pill': result,
            'confidence': result.get('confidence', 0.5),
            'interactions': [],  # Will be populated by check_interactions
            'diagnostics': {
                'method': 'Gemini AI Vision',
                'note': 'AI-powered pill identification'
            }
        }
        
    except Exception as e:
        print(f"Gemini AI error: {e}")
        return {
            'pill': {
                'name': 'Identification Failed',
                'dosage': 'Unknown',
                'category': 'Unknown',
                'description': 'Could not identify this medication',
                'imprint': 'Error',
                'color': 'Unknown',
                'shape': 'Unknown',
                'side_effects': 'Consult your pharmacist or doctor',
                'warnings': 'Always follow prescribed dosage'
            },
            'confidence': 0.1,
            'interactions': [],
            'diagnostics': {
                'method': 'Error',
                'note': f'AI identification failed: {str(e)}'
            }
        }

def get_pill_info_by_name(pill_name):
    """Get pill information by name using Gemini AI"""
    print(f"[?] Getting pill info for: {pill_name}, GEMINI_ENABLED: {GEMINI_ENABLED}")
    
    if not GEMINI_ENABLED or not model:
        print("[!] Running in demo mode - Gemini AI not available")
        
        # Check if it's in our database first
        for pill_id, data in PILL_DATABASE.items():
            if pill_name.lower() in data['name'].lower():
                return {
                    'pill': data,
                    'confidence': 0.9,
                    'interactions': [],
                    'diagnostics': {
                        'method': 'Database Lookup',
                        'note': 'Found in local database'
                    }
                }
        
        # Demo mode fallback
        return {
            'pill': {
                'name': pill_name,
                'dosage': 'See packaging',
                'category': 'Medication',
                'description': f'Information for {pill_name} (Demo Mode)',
                'imprint': 'N/A',
                'color': 'Unknown',
                'shape': 'Unknown',
                'side_effects': 'Consult your pharmacist or doctor',
                'warnings': 'Always follow prescribed dosage'
            },
            'confidence': 0.7,
            'interactions': [],
            'diagnostics': {
                'method': 'Demo Mode',
                'note': 'Set GEMINI_API_KEY for real AI information'
            }
        }
    
    try:
        prompt = f"""
        Provide detailed information about the medication: {pill_name}
        
        Return a JSON response with:
        {{
            "name": "full medication name",
            "dosage": "common dosage strength",
            "category": "drug category/class",
            "description": "what it's used for",
            "imprint": "common imprint codes if known",
            "color": "common pill color",
            "shape": "common pill shape",
            "side_effects": "common side effects",
            "warnings": "important warnings",
            "confidence": 0.85
        }}
        
        Only return JSON, no other text.
        """
        
        response = model.generate_content(prompt)
        
        # Parse the JSON response
        try:
            response_text = response.text.strip()
            if response_text.startswith('```json'):
                response_text = response_text.replace('```json', '').replace('```', '').strip()
            elif response_text.startswith('```'):
                response_text = response_text.replace('```', '').strip()
            
            result = json.loads(response_text)
            print(f"[OK] AI found info for: {result.get('name', 'Unknown')}")
            
        except json.JSONDecodeError as e:
            print(f"[!] JSON parsing failed for pill name search")
            result = {
                'name': pill_name,
                'dosage': 'See packaging',
                'category': 'Medication',
                'description': 'Information lookup failed',
                'imprint': 'N/A',
                'color': 'Unknown',
                'shape': 'Unknown',
                'side_effects': 'Consult your pharmacist or doctor',
                'warnings': 'Always follow prescribed dosage',
                'confidence': 0.3
            }
        
        return {
            'pill': result,
            'confidence': result.get('confidence', 0.7),
            'interactions': [],
            'diagnostics': {
                'method': 'Gemini AI Text Search',
                'note': 'AI-powered medication information lookup'
            }
        }
        
    except Exception as e:
        print(f"Gemini AI error: {e}")
        return {
            'pill': {
                'name': pill_name,
                'dosage': 'Unknown',
                'category': 'Unknown',
                'description': 'Could not retrieve information',
                'imprint': 'Error',
                'color': 'Unknown',
                'shape': 'Unknown',
                'side_effects': 'Consult your pharmacist or doctor',
                'warnings': 'Always follow prescribed dosage'
            },
            'confidence': 0.1,
            'interactions': [],
            'diagnostics': {
                'method': 'Error',
                'note': f'Information lookup failed: {str(e)}'
            }
        }

def analyze_prescription_with_gemini(image_bytes):
    """Analyze a prescription using Gemini AI"""
    print(f"[?] Analyzing prescription - GEMINI_ENABLED: {GEMINI_ENABLED}, model: {model is not None}")
    
    if not GEMINI_ENABLED or not model:
        # Demo mode - return sample data
        print("[DEMO] Running in demo mode - returning sample medications")
        return [
            {
                'name': 'Lisinopril',
                'dosage': '10mg',
                'frequency': 'Once daily',
                'quantity': '30 tablets',
                'refills': 2,
                'instructions': 'Take with or without food',
                'prescriber': 'Dr. Demo'
            },
            {
                'name': 'Metformin',
                'dosage': '500mg',
                'frequency': 'Twice daily',
                'quantity': '60 tablets',
                'refills': 1,
                'instructions': 'Take with meals',
                'prescriber': 'Dr. Demo'
            },
            {
                'name': 'Atorvastatin',
                'dosage': '20mg',
                'frequency': 'Once daily at bedtime',
                'quantity': '30 tablets',
                'refills': 3,
                'instructions': 'Take at bedtime',
                'prescriber': 'Dr. Demo'
            },
            {
                'name': 'Amlodipine',
                'dosage': '5mg',
                'frequency': 'Once daily',
                'quantity': '30 tablets',
                'refills': 2,
                'instructions': 'Take in the morning',
                'prescriber': 'Dr. Demo'
            }
        ]
    
    try:
        print("[AI] Using Gemini AI for prescription analysis")
        # Convert image bytes to base64
        image_b64 = base64.b64encode(image_bytes).decode('utf-8')
        
        prompt = """
        You are a medical prescription analyzer. Carefully examine this prescription image and extract ALL medications listed.
        
        Look for:
        - Medication names (generic and brand names)
        - Dosage/strength (mg, mcg, etc.)
        - Frequency (daily, twice daily, etc.)
        - Quantity prescribed
        - Number of refills
        - Special instructions
        - Prescriber information
        
        Return ONLY a valid JSON array in this exact format:
        [
            {
                "name": "medication name",
                "dosage": "strength with units",
                "frequency": "how often to take",
                "quantity": "number prescribed",
                "refills": 0,
                "instructions": "special instructions",
                "prescriber": "doctor name if visible"
            }
        ]
        
        If you find multiple medications, include ALL of them in the array.
        If no medications are clearly visible, return an empty array: []
        """
        
        # Detect image format and create the image part for Gemini
        try:
            import io
            from PIL import Image
            img = Image.open(io.BytesIO(image_bytes))
            img_format = img.format.lower() if img.format else 'jpeg'
            if img_format in ['jpeg', 'jpg']:
                mime_type = "image/jpeg"
            elif img_format == 'png':
                mime_type = "image/png"
            elif img_format == 'webp':
                mime_type = "image/webp"
            else:
                mime_type = "image/jpeg"  # Default fallback
        except:
            mime_type = "image/jpeg"  # Default fallback
        
        image_part = {
            "mime_type": mime_type,
            "data": image_b64
        }
        
        response = model.generate_content([prompt, image_part])
        print(f"[AI] Gemini response: {response.text[:200]}...")
        
        # Parse the JSON response
        try:
            # Clean the response text
            response_text = response.text.strip()
            
            # Remove markdown code blocks if present
            if response_text.startswith('```json'):
                response_text = response_text[7:]
            if response_text.startswith('```'):
                response_text = response_text[3:]
            if response_text.endswith('```'):
                response_text = response_text[:-3]
            
            response_text = response_text.strip()
            
            medications = json.loads(response_text)
            
            if not isinstance(medications, list):
                if isinstance(medications, dict):
                    medications = [medications]
                else:
                    medications = []
            
            print(f"[OK] Successfully parsed {len(medications)} medications")
            return medications
            
        except json.JSONDecodeError as e:
            print(f"[X] JSON parsing failed: {e}")
            print(f"Raw response: {response.text}")
            # Try to extract medications from text response
            medications = []
            return medications
        
    except Exception as e:
        print(f"[X] Gemini AI prescription analysis error: {e}")
        return []


def analyze_food_with_gemini(image_bytes):
    """Analyze food image and return detailed nutrition information using Gemini AI"""
    print(f"[FOOD] analyze_food_with_gemini called, GEMINI_ENABLED: {GEMINI_ENABLED}, model: {model is not None}")
    
    if not GEMINI_ENABLED or not model:
        print("[!] Running in demo mode - Gemini AI not available")
        
        # Demo mode - return sample food data
        import random
        demo_foods = [
            {
                'food_name': 'Grilled Chicken Salad',
                'serving_size': '1 bowl (350g)',
                'calories': 320,
                'macros': {
                    'protein': 35,
                    'carbohydrates': 15,
                    'fat': 14,
                    'fiber': 6,
                    'sugar': 4,
                    'saturated_fat': 3,
                    'sodium': 480,
                    'cholesterol': 85
                },
                'vitamins_minerals': [
                    {'name': 'Vitamin A', 'amount': '45%', 'daily_value': 45},
                    {'name': 'Vitamin C', 'amount': '30%', 'daily_value': 30},
                    {'name': 'Iron', 'amount': '15%', 'daily_value': 15},
                    {'name': 'Calcium', 'amount': '8%', 'daily_value': 8},
                    {'name': 'Potassium', 'amount': '12%', 'daily_value': 12}
                ],
                'health_score': 85,
                'health_tags': ['High Protein', 'Low Carb', 'Good Fiber'],
                'warnings': [],
                'ingredients': ['Grilled chicken breast', 'Mixed greens', 'Cherry tomatoes', 'Cucumber', 'Olive oil dressing']
            },
            {
                'food_name': 'Pepperoni Pizza Slice',
                'serving_size': '1 slice (107g)',
                'calories': 298,
                'macros': {
                    'protein': 12,
                    'carbohydrates': 34,
                    'fat': 13,
                    'fiber': 2,
                    'sugar': 4,
                    'saturated_fat': 5,
                    'sodium': 640,
                    'cholesterol': 28
                },
                'vitamins_minerals': [
                    {'name': 'Calcium', 'amount': '20%', 'daily_value': 20},
                    {'name': 'Vitamin A', 'amount': '8%', 'daily_value': 8},
                    {'name': 'Iron', 'amount': '10%', 'daily_value': 10},
                    {'name': 'Sodium', 'amount': '28%', 'daily_value': 28}
                ],
                'health_score': 45,
                'health_tags': ['Good Calcium'],
                'warnings': ['High in saturated fat', 'High sodium content'],
                'ingredients': ['Pizza dough', 'Tomato sauce', 'Mozzarella cheese', 'Pepperoni']
            },
            {
                'food_name': 'Apple',
                'serving_size': '1 medium (182g)',
                'calories': 95,
                'macros': {
                    'protein': 0.5,
                    'carbohydrates': 25,
                    'fat': 0.3,
                    'fiber': 4.4,
                    'sugar': 19,
                    'saturated_fat': 0,
                    'sodium': 2,
                    'cholesterol': 0
                },
                'vitamins_minerals': [
                    {'name': 'Vitamin C', 'amount': '14%', 'daily_value': 14},
                    {'name': 'Potassium', 'amount': '6%', 'daily_value': 6},
                    {'name': 'Vitamin K', 'amount': '5%', 'daily_value': 5},
                    {'name': 'Fiber', 'amount': '17%', 'daily_value': 17}
                ],
                'health_score': 90,
                'health_tags': ['Natural', 'Good Fiber', 'Low Fat', 'Antioxidants'],
                'warnings': [],
                'ingredients': ['Fresh apple']
            }
        ]
        
        selected_food = random.choice(demo_foods)
        print(f"[DEMO] Demo mode returning: {selected_food['food_name']}")
        
        return {
            'success': True,
            'food': selected_food,
            'confidence': 0.85,
            'diagnostics': {
                'method': 'Demo Mode',
                'note': 'Set GEMINI_API_KEY environment variable for real AI food analysis'
            }
        }
    
    try:
        # Convert image bytes to base64
        image_b64 = base64.b64encode(image_bytes).decode('utf-8')
        
        prompt = """
        You are a nutrition analysis AI. Analyze this food image and provide detailed nutritional information.
        
        Identify the food item(s) and estimate the nutritional content. Be as accurate as possible based on the visible food.
        
        Return ONLY a valid JSON response in this exact format:
        {
            "food_name": "name of the food or dish",
            "serving_size": "estimated serving size with weight in grams",
            "calories": 250,
            "macros": {
                "protein": 15,
                "carbohydrates": 30,
                "fat": 10,
                "fiber": 5,
                "sugar": 8,
                "saturated_fat": 3,
                "sodium": 500,
                "cholesterol": 25
            },
            "vitamins_minerals": [
                {"name": "Vitamin A", "amount": "15%", "daily_value": 15},
                {"name": "Vitamin C", "amount": "20%", "daily_value": 20},
                {"name": "Iron", "amount": "10%", "daily_value": 10},
                {"name": "Calcium", "amount": "5%", "daily_value": 5},
                {"name": "Potassium", "amount": "8%", "daily_value": 8}
            ],
            "health_score": 75,
            "health_tags": ["High Protein", "Good Fiber"],
            "warnings": ["High in sodium"],
            "ingredients": ["ingredient1", "ingredient2"]
        }
        
        Notes:
        - All macros should be in grams (except sodium in mg and cholesterol in mg)
        - health_score is 0-100 (100 being healthiest)
        - health_tags are positive attributes like "High Protein", "Low Fat", "Good Fiber", "Natural", "Antioxidants"
        - warnings are health concerns like "High sodium", "High sugar", "High saturated fat"
        - Include at least 5 vitamins/minerals with their % daily value
        - Be realistic with portion estimates based on what's visible
        
        Only return JSON, no other text.
        """
        
        # Detect image format
        try:
            import io
            from PIL import Image
            img = Image.open(io.BytesIO(image_bytes))
            img_format = img.format.lower() if img.format else 'jpeg'
            if img_format in ['jpeg', 'jpg']:
                mime_type = "image/jpeg"
            elif img_format == 'png':
                mime_type = "image/png"
            elif img_format == 'webp':
                mime_type = "image/webp"
            else:
                mime_type = "image/jpeg"
        except:
            mime_type = "image/jpeg"
        
        image_part = {
            "mime_type": mime_type,
            "data": image_b64
        }
        
        response = model.generate_content([prompt, image_part])
        
        # Parse the JSON response
        try:
            response_text = response.text.strip()
            if response_text.startswith('```json'):
                response_text = response_text.replace('```json', '').replace('```', '').strip()
            elif response_text.startswith('```'):
                response_text = response_text.replace('```', '').strip()
            
            result = json.loads(response_text)
            print(f"[OK] AI identified food: {result.get('food_name', 'Unknown')}")
            
            return {
                'success': True,
                'food': result,
                'confidence': 0.85,
                'diagnostics': {
                    'method': 'Gemini AI Vision',
                    'note': 'AI-powered food nutrition analysis'
                }
            }
            
        except json.JSONDecodeError as e:
            print(f"[!] JSON parsing failed for food analysis: {e}")
            print(f"Raw response: {response.text}")
            
            # Return a basic response
            return {
                'success': False,
                'food': {
                    'food_name': 'Unknown Food',
                    'serving_size': 'Unknown',
                    'calories': 0,
                    'macros': {
                        'protein': 0,
                        'carbohydrates': 0,
                        'fat': 0,
                        'fiber': 0,
                        'sugar': 0,
                        'saturated_fat': 0,
                        'sodium': 0,
                        'cholesterol': 0
                    },
                    'vitamins_minerals': [],
                    'health_score': 0,
                    'health_tags': [],
                    'warnings': ['Could not analyze this food image'],
                    'ingredients': []
                },
                'confidence': 0.2,
                'diagnostics': {
                    'method': 'Error',
                    'note': 'AI could not parse nutritional information'
                }
            }
            
    except Exception as e:
        error_str = str(e)
        print(f"[X] Gemini AI food analysis error: {error_str}")
        
        # Check if this is a rate limit error - fall back to demo data
        if '429' in error_str or 'quota' in error_str.lower() or 'rate' in error_str.lower():
            print("[!] Rate limit hit - falling back to demo mode")
            import random
            demo_foods = [
                {
                    'food_name': 'Mixed Meal (Demo)',
                    'serving_size': '1 serving (estimated)',
                    'calories': 450,
                    'macros': {
                        'protein': 25,
                        'carbohydrates': 45,
                        'fat': 18,
                        'fiber': 6,
                        'sugar': 8,
                        'saturated_fat': 5,
                        'sodium': 650,
                        'cholesterol': 45
                    },
                    'vitamins_minerals': [
                        {'name': 'Vitamin A', 'amount': '20%', 'daily_value': 20},
                        {'name': 'Vitamin C', 'amount': '15%', 'daily_value': 15},
                        {'name': 'Iron', 'amount': '12%', 'daily_value': 12},
                        {'name': 'Calcium', 'amount': '10%', 'daily_value': 10},
                        {'name': 'Potassium', 'amount': '8%', 'daily_value': 8}
                    ],
                    'health_score': 65,
                    'health_tags': ['Balanced', 'Good Protein'],
                    'warnings': ['Demo mode - API rate limit reached. Try again later for real analysis.'],
                    'ingredients': ['Various ingredients detected']
                },
                {
                    'food_name': 'Healthy Dish (Demo)',
                    'serving_size': '1 plate (estimated)',
                    'calories': 380,
                    'macros': {
                        'protein': 30,
                        'carbohydrates': 35,
                        'fat': 12,
                        'fiber': 8,
                        'sugar': 6,
                        'saturated_fat': 3,
                        'sodium': 480,
                        'cholesterol': 55
                    },
                    'vitamins_minerals': [
                        {'name': 'Vitamin A', 'amount': '35%', 'daily_value': 35},
                        {'name': 'Vitamin C', 'amount': '40%', 'daily_value': 40},
                        {'name': 'Iron', 'amount': '15%', 'daily_value': 15},
                        {'name': 'Calcium', 'amount': '12%', 'daily_value': 12}
                    ],
                    'health_score': 78,
                    'health_tags': ['High Protein', 'Good Fiber', 'Low Sugar'],
                    'warnings': ['Demo mode - API rate limit reached. Try again later for real analysis.'],
                    'ingredients': ['Various healthy ingredients']
                }
            ]
            
            selected_food = random.choice(demo_foods)
            return {
                'success': True,
                'food': selected_food,
                'confidence': 0.6,
                'diagnostics': {
                    'method': 'Demo Mode (Rate Limited)',
                    'note': 'Gemini API quota exceeded. Showing sample data. Try again in a few minutes.'
                }
            }
        
        return {
            'success': False,
            'food': {
                'food_name': 'Analysis Failed',
                'serving_size': 'Unknown',
                'calories': 0,
                'macros': {
                    'protein': 0,
                    'carbohydrates': 0,
                    'fat': 0,
                    'fiber': 0,
                    'sugar': 0,
                    'saturated_fat': 0,
                    'sodium': 0,
                    'cholesterol': 0
                },
                'vitamins_minerals': [],
                'health_score': 0,
                'health_tags': [],
                'warnings': [f'Analysis failed: {error_str}'],
                'ingredients': []
            },
            'confidence': 0.1,
            'diagnostics': {
                'method': 'Error',
                'note': f'Food analysis failed: {error_str}'
            }
        }
