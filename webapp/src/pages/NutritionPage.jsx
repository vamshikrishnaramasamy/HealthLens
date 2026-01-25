import { useState } from 'react';
import { Camera, History, Sparkles } from 'lucide-react';
import { useApp } from '../context/AppContext';
import FoodScanner from '../components/nutrition/FoodScanner';
import NutritionHistory from '../components/nutrition/NutritionHistory';
import MealRecommendations from '../components/nutrition/MealRecommendations';

export default function NutritionPage() {
    const { darkMode } = useApp();
    const [view, setView] = useState('scan'); // 'scan', 'history', or 'recommendations'

    return (
        <div className="pb-24 animate-fade-in">
            {/* Header */}
            <div className="relative overflow-hidden rounded-3xl p-8 mb-8">
                <div className={`absolute inset-0 ${darkMode
                    ? 'bg-gradient-to-br from-green-900/50 via-gray-900 to-gray-900'
                    : 'bg-gradient-to-br from-green-100 via-white to-white'
                    }`} />
                <div className="absolute top-0 right-0 w-64 h-64 bg-green-500/20 rounded-full blur-3xl -mr-32 -mt-32" />
                <div className="absolute bottom-0 left-0 w-64 h-64 bg-emerald-500/20 rounded-full blur-3xl -ml-32 -mb-32" />

                <div className="relative z-10 text-center">
                    <h1 className={`text-4xl md:text-5xl font-extrabold mb-4 tracking-tight ${darkMode
                        ? 'text-transparent bg-clip-text bg-gradient-to-r from-green-300 to-emerald-300'
                        : 'text-transparent bg-clip-text bg-gradient-to-r from-green-600 to-emerald-600'
                        }`}>
                        Nutrition Tracker
                    </h1>
                    <p className={`text-lg font-medium max-w-2xl mx-auto ${darkMode ? 'text-gray-400' : 'text-gray-600'}`}>
                        Scan food, track intake, and get AI meal recommendations
                    </p>
                </div>
            </div>

            {/* View Toggle */}
            <div className="flex justify-center mb-8">
                <div className={`rounded-full p-1 flex gap-1 ${darkMode ? 'bg-gray-800' : 'bg-gray-100'}`}>
                    <button
                        onClick={() => setView('scan')}
                        className={`px-4 py-2 rounded-full font-semibold transition-all flex items-center gap-2 ${view === 'scan'
                            ? 'bg-gradient-to-r from-green-500 to-emerald-500 text-white shadow-lg'
                            : darkMode ? 'text-gray-300 hover:text-gray-100' : 'text-gray-600 hover:text-gray-800'
                            }`}
                    >
                        <Camera className="w-4 h-4" />
                        Scan
                    </button>
                    <button
                        onClick={() => setView('recommendations')}
                        className={`px-4 py-2 rounded-full font-semibold transition-all flex items-center gap-2 ${view === 'recommendations'
                            ? 'bg-gradient-to-r from-amber-500 to-orange-500 text-white shadow-lg'
                            : darkMode ? 'text-gray-300 hover:text-gray-100' : 'text-gray-600 hover:text-gray-800'
                            }`}
                    >
                        <Sparkles className="w-4 h-4" />
                        AI Meals
                    </button>
                    <button
                        onClick={() => setView('history')}
                        className={`px-4 py-2 rounded-full font-semibold transition-all flex items-center gap-2 ${view === 'history'
                            ? 'bg-gradient-to-r from-green-500 to-emerald-500 text-white shadow-lg'
                            : darkMode ? 'text-gray-300 hover:text-gray-100' : 'text-gray-600 hover:text-gray-800'
                            }`}
                    >
                        <History className="w-4 h-4" />
                        History
                    </button>
                </div>
            </div>

            {/* Content */}
            {view === 'scan' && <FoodScanner />}
            {view === 'recommendations' && <MealRecommendations />}
            {view === 'history' && <NutritionHistory />}
        </div>
    );
}
