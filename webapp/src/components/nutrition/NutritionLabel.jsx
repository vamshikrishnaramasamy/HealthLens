import { AlertCircle } from 'lucide-react';
import { useApp } from '../../context/AppContext';

export default function NutritionLabel({ food, confidence }) {
    const { darkMode } = useApp();

    if (!food) return null;

    // Apple icon for header
    const AppleIcon = () => (
        <svg className="w-10 h-10" viewBox="0 0 24 24" fill="none" stroke="currentColor" strokeWidth="2">
            <path d="M12 20.94c1.5 0 2.75 1.06 4 1.06 3 0 6-8 6-12.22A4.91 4.91 0 0 0 17 5c-2.22 0-4 1.44-5 2-1-.56-2.78-2-5-2a4.9 4.9 0 0 0-5 4.78C2 14 5 22 8 22c1.25 0 2.5-1.06 4-1.06Z" />
            <path d="M10 2c1 .5 2 2 2 5" />
        </svg>
    );

    const getScoreColor = (score) => {
        if (score >= 70) return '#10B981';
        if (score >= 40) return '#F59E0B';
        return '#EF4444';
    };

    return (
        <div className="space-y-6 animate-fade-in">
            {/* Success Header */}
            <div className="bg-gradient-to-br from-green-500 to-emerald-600 rounded-3xl p-8 text-white shadow-2xl">
                <div className="flex items-center gap-4">
                    <div className="w-16 h-16 rounded-full bg-white/20 flex items-center justify-center backdrop-blur">
                        <AppleIcon />
                    </div>
                    <div>
                        <h2 className="text-3xl font-bold">{food.food_name}</h2>
                        <p className="text-green-100">
                            Serving: {food.serving_size} • {Math.round((confidence || 0.85) * 100)}% confidence
                        </p>
                    </div>
                </div>
            </div>

            {/* Nutrition Label Card */}
            <div className={`rounded-3xl shadow-xl overflow-hidden ${darkMode ? 'bg-gray-800' : 'bg-white'}`}>
                {/* Header */}
                <div className={`p-6 border-b-8 ${darkMode ? 'border-gray-600' : 'border-black'}`}>
                    <h3 className={`text-4xl font-black ${darkMode ? 'text-gray-100' : 'text-gray-900'}`}>
                        Nutrition Facts
                    </h3>
                    <p className={`text-lg mt-1 ${darkMode ? 'text-gray-400' : 'text-gray-600'}`}>
                        {food.serving_size}
                    </p>
                </div>

                <div className="p-6">
                    {/* Calories */}
                    <div className={`flex justify-between items-baseline py-3 border-b-4 ${darkMode ? 'border-gray-600' : 'border-black'}`}>
                        <span className={`text-2xl font-bold ${darkMode ? 'text-gray-100' : 'text-gray-900'}`}>Calories</span>
                        <span className={`text-5xl font-black ${darkMode ? 'text-gray-100' : 'text-gray-900'}`}>{food.calories}</span>
                    </div>

                    {/* Daily Value Header */}
                    <div className={`text-right py-2 text-sm font-bold ${darkMode ? 'text-gray-400' : 'text-gray-600'}`}>
                        % Daily Value*
                    </div>

                    {/* Macronutrients */}
                    <div className={`space-y-0 ${darkMode ? 'text-gray-100' : 'text-gray-900'}`}>
                        <MacroRow label="Total Fat" value={food.macros?.fat} unit="g" dv={65} darkMode={darkMode} bold />
                        {food.macros?.saturated_fat !== undefined && (
                            <MacroRow label="Saturated Fat" value={food.macros.saturated_fat} unit="g" dv={20} darkMode={darkMode} indent />
                        )}
                        {food.macros?.cholesterol !== undefined && (
                            <MacroRow label="Cholesterol" value={food.macros.cholesterol} unit="mg" dv={300} darkMode={darkMode} bold />
                        )}
                        {food.macros?.sodium !== undefined && (
                            <MacroRow label="Sodium" value={food.macros.sodium} unit="mg" dv={2300} darkMode={darkMode} bold />
                        )}
                        <MacroRow label="Total Carbohydrate" value={food.macros?.carbohydrates} unit="g" dv={300} darkMode={darkMode} bold />
                        <MacroRow label="Dietary Fiber" value={food.macros?.fiber} unit="g" dv={25} darkMode={darkMode} indent />
                        <MacroRow label="Total Sugars" value={food.macros?.sugar} unit="g" darkMode={darkMode} indent noDv />
                        <MacroRow label="Protein" value={food.macros?.protein} unit="g" dv={50} darkMode={darkMode} bold />
                    </div>

                    {/* Vitamins & Minerals */}
                    {food.vitamins_minerals && food.vitamins_minerals.length > 0 && (
                        <div className={`pt-4 mt-4 border-t-4 ${darkMode ? 'border-gray-600' : 'border-black'}`}>
                            <div className="grid grid-cols-2 gap-2">
                                {food.vitamins_minerals.map((vitamin, idx) => (
                                    <div key={idx} className={`flex justify-between py-1 ${darkMode ? 'text-gray-300' : 'text-gray-700'}`}>
                                        <span>{vitamin.name}</span>
                                        <span className="font-bold">{vitamin.amount}</span>
                                    </div>
                                ))}
                            </div>
                        </div>
                    )}

                    {/* Footnote */}
                    <p className={`text-xs mt-4 ${darkMode ? 'text-gray-500' : 'text-gray-500'}`}>
                        * Percent Daily Values are based on a 2,000 calorie diet.
                    </p>
                </div>
            </div>

            {/* Health Score Card */}
            <div className={`card ${darkMode ? 'bg-gray-800' : 'bg-white'}`}>
                <h3 className={`text-xl font-bold mb-4 ${darkMode ? 'text-gray-100' : 'text-gray-900'}`}>
                    Health Score
                </h3>

                <div className="flex items-center gap-6">
                    {/* Score Circle */}
                    <div className="relative w-24 h-24 flex-shrink-0">
                        <svg className="w-24 h-24 transform -rotate-90">
                            <circle
                                cx="48"
                                cy="48"
                                r="40"
                                stroke={darkMode ? '#374151' : '#E5E7EB'}
                                strokeWidth="8"
                                fill="none"
                            />
                            <circle
                                cx="48"
                                cy="48"
                                r="40"
                                stroke={getScoreColor(food.health_score)}
                                strokeWidth="8"
                                fill="none"
                                strokeDasharray={`${(food.health_score / 100) * 251} 251`}
                                strokeLinecap="round"
                            />
                        </svg>
                        <div className="absolute inset-0 flex items-center justify-center">
                            <span className={`text-2xl font-bold ${darkMode ? 'text-gray-100' : 'text-gray-900'}`}>
                                {food.health_score}
                            </span>
                        </div>
                    </div>

                    {/* Health Tags */}
                    <div className="flex-1">
                        <div className="flex flex-wrap gap-2">
                            {food.health_tags?.map((tag, idx) => (
                                <span
                                    key={idx}
                                    className="px-3 py-1 bg-green-100 text-green-800 rounded-full text-sm font-medium"
                                >
                                    {tag}
                                </span>
                            ))}
                        </div>
                    </div>
                </div>
            </div>

            {/* Warnings */}
            {food.warnings && food.warnings.length > 0 && (
                <div className={`card border-2 ${darkMode ? 'bg-orange-900/30 border-orange-700' : 'bg-orange-50 border-orange-200'}`}>
                    <div className={`flex items-center gap-2 mb-3 ${darkMode ? 'text-orange-300' : 'text-orange-800'}`}>
                        <AlertCircle className="w-5 h-5" />
                        <h3 className="text-lg font-bold">Health Warnings</h3>
                    </div>
                    <ul className="space-y-2">
                        {food.warnings.map((warning, idx) => (
                            <li key={idx} className={`flex items-start gap-2 ${darkMode ? 'text-orange-200' : 'text-orange-700'}`}>
                                <span className="text-orange-500">•</span>
                                {warning}
                            </li>
                        ))}
                    </ul>
                </div>
            )}

            {/* Ingredients */}
            {food.ingredients && food.ingredients.length > 0 && (
                <div className={`card ${darkMode ? 'bg-gray-800' : 'bg-white'}`}>
                    <h3 className={`text-lg font-bold mb-3 ${darkMode ? 'text-gray-100' : 'text-gray-900'}`}>
                        Detected Ingredients
                    </h3>
                    <div className="flex flex-wrap gap-2">
                        {food.ingredients.map((ingredient, idx) => (
                            <span
                                key={idx}
                                className={`px-3 py-1 rounded-full text-sm ${darkMode ? 'bg-gray-700 text-gray-300' : 'bg-gray-100 text-gray-700'}`}
                            >
                                {ingredient}
                            </span>
                        ))}
                    </div>
                </div>
            )}
        </div>
    );
}

function MacroRow({ label, value, unit, dv, darkMode, bold, indent, noDv }) {
    const displayValue = value || 0;
    const percentage = dv ? Math.round((displayValue / dv) * 100) : null;

    return (
        <div className={`flex justify-between py-2 border-t ${darkMode ? 'border-gray-700' : 'border-gray-200'} ${indent ? 'pl-6' : ''} ${darkMode ? 'text-gray-100' : 'text-gray-900'}`}>
            <span className={indent ? '' : ''}>
                {bold ? <strong>{label}</strong> : label} {displayValue}{unit}
            </span>
            {!noDv && percentage !== null && (
                <span className="font-bold">{percentage}%</span>
            )}
        </div>
    );
}
