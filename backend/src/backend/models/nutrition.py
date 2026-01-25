from . import db
from datetime import datetime

class NutritionEntry(db.Model):
    __tablename__ = 'nutrition_entries'
    
    id = db.Column(db.Integer, primary_key=True)
    user_id = db.Column(db.Integer, db.ForeignKey('user.id'), nullable=False)
    food_name = db.Column(db.String(200), nullable=False)
    serving_size = db.Column(db.String(100))
    calories = db.Column(db.Integer, default=0)
    protein = db.Column(db.Float, default=0)
    carbohydrates = db.Column(db.Float, default=0)
    fat = db.Column(db.Float, default=0)
    fiber = db.Column(db.Float, default=0)
    sugar = db.Column(db.Float, default=0)
    saturated_fat = db.Column(db.Float, default=0)
    sodium = db.Column(db.Float, default=0)
    cholesterol = db.Column(db.Float, default=0)
    health_score = db.Column(db.Integer, default=0)
    vitamins_minerals = db.Column(db.Text)  # JSON string
    date = db.Column(db.Date, nullable=False)
    time = db.Column(db.String(10))
    created_at = db.Column(db.DateTime, default=datetime.utcnow)
    
    user = db.relationship('User', backref=db.backref('nutrition_entries', lazy=True))
    
    def to_dict(self):
        import json
        return {
            'id': self.id,
            'food_name': self.food_name,
            'serving_size': self.serving_size,
            'calories': self.calories,
            'macros': {
                'protein': self.protein,
                'carbohydrates': self.carbohydrates,
                'fat': self.fat,
                'fiber': self.fiber,
                'sugar': self.sugar,
                'saturated_fat': self.saturated_fat,
                'sodium': self.sodium,
                'cholesterol': self.cholesterol
            },
            'health_score': self.health_score,
            'vitamins_minerals': json.loads(self.vitamins_minerals) if self.vitamins_minerals else [],
            'date': self.date.isoformat() if self.date else None,
            'time': self.time,
            'created_at': self.created_at.isoformat() if self.created_at else None
        }
