import { useState, useEffect } from 'react';
import { Sparkles, Clock, ChefHat, Flame, RefreshCw, Utensils, Target } from 'lucide-react';
import { useApp } from '../../context/AppContext';
import { foodApi } from '../../utils/api';

export default function MealRecommendations() {
    const { darkMode, showMessage } = useApp();
    const [loading, setLoading] = useState(false);
    const [recommendations, setRecommendations] = useState([]);
    const [nutritionData, setNutritionData] = useState(null);
    const [preferences, setPreferences] = useState({
        vegetarian: false,
        vegan: false,
        gluten_free: false,
        dairy_free: false,
        low_carb: false,
        high_protein: false
    });

    useEffect(() => {
        fetchRecommendations();
    }, []);

    async function fetchRecommendations() {
        setLoading(true);
        try {
            const today = new Date().toISOString().split('T')[0];
            const res = await foodApi.getRecommendations(today, preferences);
            if (res.ok) {
                const data = await res.json();
                setRecommendations(data.recommendations || []);
                setNutritionData({
                    goals: data.daily_goals,
                    consumed: data.consumed,
                    remaining: data.remaining,
                    remainingAfter: data.remaining_after
                });
            } else {
                showMessage('Could not load recommendations', 'error');
            }
        } catch (err) {
            console.error('Error fetching recommendations:', err);
            showMessage('Error loading recommendations', 'error');
        } finally {
            setLoading(false);
        }
    }

    function togglePreference(key) {
        setPreferences(prev => ({ ...prev, [key]: !prev[key] }));
    }

    const difficultyColor = (difficulty) => {
        switch (difficulty?.toLowerCase()) {
            case 'easy': return 'text-green-500';
            case 'medium': return 'text-yellow-500';
            case 'hard': return 'text-red-500';
            default: return 'text-gray-500';
        }
    };

    const mealTypeIcon = (type) => {
        switch (type?.toLowerCase()) {
            case 'breakfast': return '🌅';
            case 'lunch': return '☀️';
            case 'dinner': return '🌙';
            case 'snack': return '🍎';
            default: return '🍽️';
        }
    };

    return (
        <div className="space-y-6 animate-fade-in">
            {/* Header */}
            <div className={`card ${darkMode ? 'bg-gray-800' : 'bg-white'}`}>
                <div className="flex items-center gap-3 mb-4">
                    <div className="w-12 h-12 rounded-xl bg-gradient-to-br from-amber-500 to-orange-500 flex items-center justify-center">
                        <Sparkles className="w-6 h-6 text-white" />
                    </div>
                    <div>
                        <h2 className={`text-xl font-bold ${darkMode ? 'text-gray-100' : 'text-gray-900'}`}>
                            AI Meal Recommendations
                        </h2>
                        <p className={`text-sm ${darkMode ? 'text-gray-400' : 'text-gray-500'}`}>
                            Personalized suggestions to hit your nutrition goals
                        </p>
                    </div>
                </div>

                {/* Remaining Nutrition Summary */}
                {nutritionData && (
                    <div className={`rounded-xl p-4 mb-4 ${darkMode ? 'bg-gray-700' : 'bg-gray-100'}`}>
                        <div className="flex items-center gap-2 mb-3">
                            <Target className={`w-4 h-4 ${darkMode ? 'text-amber-400' : 'text-amber-600'}`} />
                            <span className={`text-sm font-medium ${darkMode ? 'text-gray-300' : 'text-gray-700'}`}>
                                Remaining Today
                            </span>
                        </div>
                        <div className="grid grid-cols-5 gap-2 text-center">
                            <NutrientBadge label="Calories" value={nutritionData.remaining?.calories} unit="kcal" darkMode={darkMode} />
                            <NutrientBadge label="Protein" value={nutritionData.remaining?.protein} unit="g" darkMode={darkMode} />
                            <NutrientBadge label="Carbs" value={nutritionData.remaining?.carbohydrates} unit="g" darkMode={darkMode} />
                            <NutrientBadge label="Fat" value={nutritionData.remaining?.fat} unit="g" darkMode={darkMode} />
                            <NutrientBadge label="Fiber" value={nutritionData.remaining?.fiber} unit="g" darkMode={darkMode} />
                        </div>
                    </div>
                )}

                {/* Dietary Preferences */}
                <div className="mb-4">
                    <p className={`text-sm mb-2 ${darkMode ? 'text-gray-400' : 'text-gray-500'}`}>Dietary preferences:</p>
                    <div className="flex flex-wrap gap-2">
                        {Object.entries({
                            vegetarian: '🥬 Vegetarian',
                            vegan: '🌱 Vegan',
                            gluten_free: '🌾 Gluten-Free',
                            dairy_free: '🥛 Dairy-Free',
                            low_carb: '📉 Low Carb',
                            high_protein: '💪 High Protein'
                        }).map(([key, label]) => (
                            <button
                                key={key}
                                onClick={() => togglePreference(key)}
                                className={`px-3 py-1.5 rounded-full text-sm font-medium transition-all ${preferences[key]
                                    ? 'bg-amber-500 text-white'
                                    : darkMode ? 'bg-gray-700 text-gray-300 hover:bg-gray-600' : 'bg-gray-200 text-gray-600 hover:bg-gray-300'
                                    }`}
                            >
                                {label}
                            </button>
                        ))}
                    </div>
                </div>

                {/* Refresh Button */}
                <button
                    onClick={fetchRecommendations}
                    disabled={loading}
                    className="w-full py-3 rounded-xl font-semibold bg-gradient-to-r from-amber-500 to-orange-500 text-white flex items-center justify-center gap-2 hover:scale-[1.02] transition-transform disabled:opacity-50"
                >
                    <RefreshCw className={`w-5 h-5 ${loading ? 'animate-spin' : ''}`} />
                    {loading ? 'Getting Recommendations...' : 'Get New Recommendations'}
                </button>
            </div>

            {/* Recommendations List */}
            {loading ? (
                <div className="text-center py-12">
                    <div className="animate-spin w-10 h-10 border-4 border-amber-500 border-t-transparent rounded-full mx-auto mb-4" />
                    <p className={darkMode ? 'text-gray-400' : 'text-gray-500'}>Finding perfect meals for you...</p>
                </div>
            ) : recommendations.length === 0 ? (
                <div className={`card ${darkMode ? 'bg-gray-800' : 'bg-white'} text-center py-8`}>
                    <ChefHat className={`w-12 h-12 mx-auto mb-3 ${darkMode ? 'text-gray-600' : 'text-gray-400'}`} />
                    <p className={darkMode ? 'text-gray-400' : 'text-gray-500'}>No recommendations yet</p>
                    <p className={`text-sm ${darkMode ? 'text-gray-500' : 'text-gray-400'}`}>
                        Click the button above to get personalized meal suggestions
                    </p>
                </div>
            ) : (
                <div className="space-y-4">
                    {recommendations.map((meal, idx) => (
                        <MealCard key={idx} meal={meal} darkMode={darkMode} difficultyColor={difficultyColor} mealTypeIcon={mealTypeIcon} />
                    ))}
                </div>
            )}

            {/* After Recommendations Summary */}
            {nutritionData?.remainingAfter && recommendations.length > 0 && (
                <div className={`card ${darkMode ? 'bg-green-900/30 border border-green-700' : 'bg-green-50 border border-green-200'}`}>
                    <div className="flex items-center gap-2 mb-2">
                        <span className="text-green-500">✓</span>
                        <span className={`font-medium ${darkMode ? 'text-green-300' : 'text-green-700'}`}>
                            After eating these meals
                        </span>
                    </div>
                    <p className={`text-sm ${darkMode ? 'text-green-200' : 'text-green-600'}`}>
                        You'll have ~{nutritionData.remainingAfter.calories || 0} calories and ~{nutritionData.remainingAfter.protein || 0}g protein remaining
                    </p>
                </div>
            )}
        </div>
    );
}

function NutrientBadge({ label, value, unit, darkMode }) {
    return (
        <div>
            <p className={`text-lg font-bold ${darkMode ? 'text-gray-100' : 'text-gray-900'}`}>
                {Math.round(value || 0)}
            </p>
            <p className={`text-xs ${darkMode ? 'text-gray-400' : 'text-gray-500'}`}>{label}</p>
        </div>
    );
}

function MealCard({ meal, darkMode, difficultyColor, mealTypeIcon }) {
    const [expanded, setExpanded] = useState(false);

    return (
        <div className={`card ${darkMode ? 'bg-gray-800' : 'bg-white'} overflow-hidden`}>
            <div className="flex items-start gap-4">
                <div className="text-3xl">{mealTypeIcon(meal.meal_type)}</div>
                <div className="flex-1">
                    <div className="flex items-center gap-2 mb-1">
                        <h3 className={`text-lg font-bold ${darkMode ? 'text-gray-100' : 'text-gray-900'}`}>
                            {meal.meal_name}
                        </h3>
                        <span className={`px-2 py-0.5 rounded-full text-xs font-medium ${darkMode ? 'bg-gray-700 text-gray-300' : 'bg-gray-200 text-gray-600'}`}>
                            {meal.meal_type}
                        </span>
                    </div>
                    <p className={`text-sm mb-3 ${darkMode ? 'text-gray-400' : 'text-gray-500'}`}>
                        {meal.description}
                    </p>

                    {/* Quick Stats */}
                    <div className="flex items-center gap-4 text-sm mb-3">
                        <span className={`flex items-center gap-1 ${darkMode ? 'text-amber-400' : 'text-amber-600'}`}>
                            <Flame className="w-4 h-4" />
                            {meal.estimated_nutrition?.calories} cal
                        </span>
                        <span className={`flex items-center gap-1 ${darkMode ? 'text-gray-400' : 'text-gray-500'}`}>
                            <Clock className="w-4 h-4" />
                            {meal.prep_time}
                        </span>
                        <span className={`flex items-center gap-1 ${difficultyColor(meal.difficulty)}`}>
                            <Utensils className="w-4 h-4" />
                            {meal.difficulty}
                        </span>
                    </div>

                    {/* Why Recommended */}
                    <div className={`rounded-lg p-3 ${darkMode ? 'bg-amber-900/30' : 'bg-amber-50'}`}>
                        <p className={`text-sm ${darkMode ? 'text-amber-200' : 'text-amber-700'}`}>
                            <span className="font-medium">Why this?</span> {meal.why_recommended}
                        </p>
                    </div>

                    {/* Expandable Nutrition Details */}
                    <button
                        onClick={() => setExpanded(!expanded)}
                        className={`mt-3 text-sm font-medium ${darkMode ? 'text-amber-400' : 'text-amber-600'}`}
                    >
                        {expanded ? '▲ Hide nutrition details' : '▼ Show nutrition details'}
                    </button>

                    {expanded && (
                        <div className="mt-4 space-y-4">
                            {/* Nutrition Grid */}
                            <div className={`grid grid-cols-5 gap-2 p-3 rounded-lg ${darkMode ? 'bg-gray-700' : 'bg-gray-100'}`}>
                                <NutrientBadge label="Protein" value={meal.estimated_nutrition?.protein} unit="g" darkMode={darkMode} />
                                <NutrientBadge label="Carbs" value={meal.estimated_nutrition?.carbohydrates} unit="g" darkMode={darkMode} />
                                <NutrientBadge label="Fat" value={meal.estimated_nutrition?.fat} unit="g" darkMode={darkMode} />
                                <NutrientBadge label="Fiber" value={meal.estimated_nutrition?.fiber} unit="g" darkMode={darkMode} />
                                <NutrientBadge label="Calories" value={meal.estimated_nutrition?.calories} unit="" darkMode={darkMode} />
                            </div>

                            {/* Recipe Section */}
                            {meal.recipe_steps && (
                                <div className={`border-t pt-4 ${darkMode ? 'border-gray-700' : 'border-gray-200'}`}>
                                    <div className="grid md:grid-cols-2 gap-6">
                                        {/* Ingredients */}
                                        <div>
                                            <h4 className={`font-bold mb-3 flex items-center gap-2 ${darkMode ? 'text-gray-200' : 'text-gray-800'}`}>
                                                Shopping List
                                            </h4>
                                            <ul className="space-y-1.5 text-sm">
                                                {meal.ingredients?.map((ing, idx) => (
                                                    <li key={idx} className={`flex items-start gap-2 ${darkMode ? 'text-gray-400' : 'text-gray-600'}`}>
                                                        <span className="text-amber-500">•</span>
                                                        <span>
                                                            <span className={`font-medium ${darkMode ? 'text-gray-300' : 'text-gray-700'}`}>
                                                                {ing.amount} {ing.unit}
                                                            </span> {ing.item}
                                                        </span>
                                                    </li>
                                                ))}
                                            </ul>
                                        </div>

                                        {/* Instructions */}
                                        <div>
                                            <h4 className={`font-bold mb-3 flex items-center gap-2 ${darkMode ? 'text-gray-200' : 'text-gray-800'}`}>
                                                Instructions
                                            </h4>
                                            <ol className="space-y-3 text-sm">
                                                {meal.recipe_steps?.map((step, idx) => (
                                                    <li key={idx} className="flex gap-3">
                                                        <span className={`flex-shrink-0 w-5 h-5 rounded-full flex items-center justify-center text-xs font-bold ${darkMode ? 'bg-gray-700 text-gray-300' : 'bg-gray-200 text-gray-700'}`}>
                                                            {idx + 1}
                                                        </span>
                                                        <span className={darkMode ? 'text-gray-400' : 'text-gray-600'}>{step}</span>
                                                    </li>
                                                ))}
                                            </ol>
                                        </div>
                                    </div>

                                    {/* Tips */}
                                    {meal.tips && meal.tips.length > 0 && (
                                        <div className={`mt-4 p-3 rounded-lg text-sm ${darkMode ? 'bg-blue-900/20 text-blue-200' : 'bg-blue-50 text-blue-700'}`}>
                                            <strong>💡 Chef's Tip:</strong> {meal.tips[0]}
                                        </div>
                                    )}
                                </div>
                            )}
                        </div>
                    )}
                </div>
            </div>
        </div>
    );
}
