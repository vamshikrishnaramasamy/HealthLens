from flask import Blueprint, request, jsonify
from datetime import datetime, timedelta
import json
from models import db
from models.nutrition import NutritionEntry
from utils import token_required

nutrition_bp = Blueprint('nutrition', __name__)

@nutrition_bp.route('/entry', methods=['POST'])
@token_required
def add_entry(current_user):
    """Add a nutrition entry"""
    data = request.get_json()
    
    if not data or not data.get('food_name'):
        return jsonify({'error': 'Food name required'}), 400
    
    try:
        macros = data.get('macros', {})
        
        entry = NutritionEntry(
            user_id=current_user.id,
            food_name=data.get('food_name'),
            serving_size=data.get('serving_size', '1 serving'),
            calories=data.get('calories', 0),
            protein=macros.get('protein', 0),
            carbohydrates=macros.get('carbohydrates', 0),
            fat=macros.get('fat', 0),
            fiber=macros.get('fiber', 0),
            sugar=macros.get('sugar', 0),
            saturated_fat=macros.get('saturated_fat', 0),
            sodium=macros.get('sodium', 0),
            cholesterol=macros.get('cholesterol', 0),
            health_score=data.get('health_score', 0),
            vitamins_minerals=json.dumps(data.get('vitamins_minerals', [])),
            date=datetime.strptime(data.get('date', datetime.now().strftime('%Y-%m-%d')), '%Y-%m-%d').date(),
            time=data.get('time', datetime.now().strftime('%H:%M'))
        )
        
        db.session.add(entry)
        db.session.commit()
        
        return jsonify({'success': True, 'entry': entry.to_dict()}), 201
        
    except Exception as e:
        print(f"Error adding nutrition entry: {e}")
        return jsonify({'error': str(e)}), 500


@nutrition_bp.route('/entry/<int:entry_id>', methods=['DELETE'])
@token_required
def delete_entry(current_user, entry_id):
    """Delete a nutrition entry"""
    entry = NutritionEntry.query.filter_by(id=entry_id, user_id=current_user.id).first()
    
    if not entry:
        return jsonify({'error': 'Entry not found'}), 404
    
    db.session.delete(entry)
    db.session.commit()
    
    return jsonify({'success': True})


@nutrition_bp.route('/history', methods=['GET'])
@token_required
def get_history(current_user):
    """Get nutrition history for a date range"""
    start_date = request.args.get('start', (datetime.now() - timedelta(days=7)).strftime('%Y-%m-%d'))
    end_date = request.args.get('end', datetime.now().strftime('%Y-%m-%d'))
    
    try:
        start = datetime.strptime(start_date, '%Y-%m-%d').date()
        end = datetime.strptime(end_date, '%Y-%m-%d').date()
        
        entries = NutritionEntry.query.filter(
            NutritionEntry.user_id == current_user.id,
            NutritionEntry.date >= start,
            NutritionEntry.date <= end
        ).order_by(NutritionEntry.date.desc(), NutritionEntry.time.desc()).all()
        
        return jsonify({
            'entries': [e.to_dict() for e in entries],
            'count': len(entries)
        })
        
    except Exception as e:
        print(f"Error getting nutrition history: {e}")
        return jsonify({'error': str(e)}), 500


@nutrition_bp.route('/summary', methods=['GET'])
@token_required
def get_daily_summary(current_user):
    """Get nutrition summary for a specific day"""
    date_str = request.args.get('date', datetime.now().strftime('%Y-%m-%d'))
    
    try:
        date = datetime.strptime(date_str, '%Y-%m-%d').date()
        
        entries = NutritionEntry.query.filter(
            NutritionEntry.user_id == current_user.id,
            NutritionEntry.date == date
        ).order_by(NutritionEntry.time.desc()).all()
        
        # Calculate totals
        totals = {
            'calories': sum(e.calories for e in entries),
            'protein': sum(e.protein for e in entries),
            'carbohydrates': sum(e.carbohydrates for e in entries),
            'fat': sum(e.fat for e in entries),
            'fiber': sum(e.fiber for e in entries),
            'sugar': sum(e.sugar for e in entries),
            'sodium': sum(e.sodium for e in entries)
        }
        
        return jsonify({
            'date': date_str,
            'entries': [e.to_dict() for e in entries],
            'totals': totals,
            'count': len(entries)
        })
        
    except Exception as e:
        print(f"Error getting daily summary: {e}")
        return jsonify({'error': str(e)}), 500


@nutrition_bp.route('/recommendations', methods=['GET'])
@token_required
def get_recommendations(current_user):
    """Get AI meal recommendations based on remaining nutrition goals"""
    from services import get_meal_recommendations
    
    date_str = request.args.get('date', datetime.now().strftime('%Y-%m-%d'))
    
    # Daily goals (could be personalized per user in the future)
    daily_goals = {
        'calories': 2000,
        'protein': 50,
        'carbohydrates': 250,
        'fat': 65,
        'fiber': 25
    }
    
    try:
        date = datetime.strptime(date_str, '%Y-%m-%d').date()
        
        # Get today's nutrition entries
        entries = NutritionEntry.query.filter(
            NutritionEntry.user_id == current_user.id,
            NutritionEntry.date == date
        ).all()
        
        # Calculate consumed nutrition
        consumed = {
            'calories': sum(e.calories for e in entries),
            'protein': sum(e.protein for e in entries),
            'carbohydrates': sum(e.carbohydrates for e in entries),
            'fat': sum(e.fat for e in entries),
            'fiber': sum(e.fiber for e in entries)
        }
        
        # Calculate remaining nutrition
        remaining = {
            'calories': max(0, daily_goals['calories'] - consumed['calories']),
            'protein': max(0, daily_goals['protein'] - consumed['protein']),
            'carbohydrates': max(0, daily_goals['carbohydrates'] - consumed['carbohydrates']),
            'fat': max(0, daily_goals['fat'] - consumed['fat']),
            'fiber': max(0, daily_goals['fiber'] - consumed['fiber'])
        }
        
        # Get dietary preferences from query params
        dietary_preferences = {
            'vegetarian': request.args.get('vegetarian', 'false').lower() == 'true',
            'vegan': request.args.get('vegan', 'false').lower() == 'true',
            'gluten_free': request.args.get('gluten_free', 'false').lower() == 'true',
            'dairy_free': request.args.get('dairy_free', 'false').lower() == 'true',
            'low_carb': request.args.get('low_carb', 'false').lower() == 'true',
            'high_protein': request.args.get('high_protein', 'false').lower() == 'true'
        }
        
        # Get AI recommendations
        result = get_meal_recommendations(remaining, dietary_preferences)
        
        return jsonify({
            'date': date_str,
            'daily_goals': daily_goals,
            'consumed': consumed,
            'remaining': remaining,
            'recommendations': result.get('recommendations', []),
            'remaining_after': result.get('remaining_after', {}),
            'success': result.get('success', False),
            'diagnostics': result.get('diagnostics', {})
        })
        
    except Exception as e:
        print(f"Error getting meal recommendations: {e}")
        return jsonify({'error': str(e)}), 500

