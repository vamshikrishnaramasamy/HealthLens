import { useState, useEffect } from 'react';
import { Calendar, TrendingUp, Trash2, ChevronLeft, ChevronRight } from 'lucide-react';
import { useApp } from '../../context/AppContext';
import { foodApi } from '../../utils/api';

export default function NutritionHistory() {
    const { darkMode, showMessage } = useApp();
    const [entries, setEntries] = useState([]);
    const [summary, setSummary] = useState(null);
    const [selectedDate, setSelectedDate] = useState(new Date().toISOString().split('T')[0]);
    const [loading, setLoading] = useState(true);
    const [view, setView] = useState('day'); // 'day' or 'week'

    useEffect(() => {
        fetchData();
    }, [selectedDate, view]);

    async function fetchData() {
        setLoading(true);
        try {
            // Get daily summary
            const summaryRes = await foodApi.getDailySummary(selectedDate);
            if (summaryRes.ok) {
                const data = await summaryRes.json();
                setSummary(data);
                setEntries(data.entries || []);
            }
        } catch (err) {
            console.error('Error fetching nutrition data:', err);
        } finally {
            setLoading(false);
        }
    }

    async function deleteEntry(id) {
        try {
            const res = await foodApi.deleteEntry(id);
            if (res.ok) {
                showMessage('Entry deleted', 'success');
                fetchData();
            }
        } catch (err) {
            showMessage('Failed to delete entry', 'error');
        }
    }

    function changeDate(days) {
        const date = new Date(selectedDate);
        date.setDate(date.getDate() + days);
        setSelectedDate(date.toISOString().split('T')[0]);
    }

    const formatDate = (dateStr) => {
        const date = new Date(dateStr);
        return date.toLocaleDateString('en-US', { weekday: 'long', month: 'short', day: 'numeric' });
    };

    const isToday = selectedDate === new Date().toISOString().split('T')[0];

    // Daily goals
    const goals = {
        calories: 2000,
        protein: 50,
        carbohydrates: 300,
        fat: 65,
        fiber: 25,
    };

    const totals = summary?.totals || {
        calories: 0,
        protein: 0,
        carbohydrates: 0,
        fat: 0,
        fiber: 0,
    };

    return (
        <div className="space-y-6 animate-fade-in">
            {/* Header */}
            <div className={`card ${darkMode ? 'bg-gray-800' : 'bg-white'}`}>
                <div className="flex items-center justify-between mb-4">
                    <h2 className={`text-2xl font-bold ${darkMode ? 'text-gray-100' : 'text-gray-900'}`}>
                        Nutrition History
                    </h2>
                    <div className="flex items-center gap-2">
                        <button
                            onClick={() => setView('day')}
                            className={`px-3 py-1 rounded-lg text-sm font-medium transition-colors ${view === 'day'
                                    ? 'bg-purple-500 text-white'
                                    : darkMode ? 'bg-gray-700 text-gray-300' : 'bg-gray-100 text-gray-600'
                                }`}
                        >
                            Day
                        </button>
                        <button
                            onClick={() => setView('week')}
                            className={`px-3 py-1 rounded-lg text-sm font-medium transition-colors ${view === 'week'
                                    ? 'bg-purple-500 text-white'
                                    : darkMode ? 'bg-gray-700 text-gray-300' : 'bg-gray-100 text-gray-600'
                                }`}
                        >
                            Week
                        </button>
                    </div>
                </div>

                {/* Date Navigator */}
                <div className="flex items-center justify-between">
                    <button
                        onClick={() => changeDate(-1)}
                        className={`p-2 rounded-full transition-colors ${darkMode ? 'hover:bg-gray-700' : 'hover:bg-gray-100'}`}
                    >
                        <ChevronLeft className="w-6 h-6" />
                    </button>

                    <div className="text-center">
                        <h3 className={`text-lg font-semibold ${darkMode ? 'text-gray-100' : 'text-gray-900'}`}>
                            {formatDate(selectedDate)}
                        </h3>
                        {isToday && (
                            <span className="text-sm text-purple-500 font-medium">Today</span>
                        )}
                    </div>

                    <button
                        onClick={() => changeDate(1)}
                        disabled={isToday}
                        className={`p-2 rounded-full transition-colors ${isToday
                                ? 'opacity-30 cursor-not-allowed'
                                : darkMode ? 'hover:bg-gray-700' : 'hover:bg-gray-100'
                            }`}
                    >
                        <ChevronRight className="w-6 h-6" />
                    </button>
                </div>
            </div>

            {/* Daily Totals */}
            <div className={`card ${darkMode ? 'bg-gray-800' : 'bg-white'}`}>
                <h3 className={`text-lg font-bold mb-4 ${darkMode ? 'text-gray-100' : 'text-gray-900'}`}>
                    Daily Totals
                </h3>

                <div className="grid grid-cols-2 md:grid-cols-5 gap-4">
                    <MacroCard
                        label="Calories"
                        value={totals.calories}
                        goal={goals.calories}
                        unit=""
                        color="purple"
                        darkMode={darkMode}
                    />
                    <MacroCard
                        label="Protein"
                        value={totals.protein}
                        goal={goals.protein}
                        unit="g"
                        color="blue"
                        darkMode={darkMode}
                    />
                    <MacroCard
                        label="Carbs"
                        value={totals.carbohydrates}
                        goal={goals.carbohydrates}
                        unit="g"
                        color="yellow"
                        darkMode={darkMode}
                    />
                    <MacroCard
                        label="Fat"
                        value={totals.fat}
                        goal={goals.fat}
                        unit="g"
                        color="red"
                        darkMode={darkMode}
                    />
                    <MacroCard
                        label="Fiber"
                        value={totals.fiber}
                        goal={goals.fiber}
                        unit="g"
                        color="green"
                        darkMode={darkMode}
                    />
                </div>
            </div>

            {/* Food Entries */}
            <div className={`card ${darkMode ? 'bg-gray-800' : 'bg-white'}`}>
                <h3 className={`text-lg font-bold mb-4 ${darkMode ? 'text-gray-100' : 'text-gray-900'}`}>
                    Food Log
                </h3>

                {loading ? (
                    <div className="text-center py-8">
                        <div className="animate-spin w-8 h-8 border-4 border-purple-500 border-t-transparent rounded-full mx-auto" />
                    </div>
                ) : entries.length === 0 ? (
                    <div className="text-center py-8">
                        <Calendar className={`w-12 h-12 mx-auto mb-3 ${darkMode ? 'text-gray-600' : 'text-gray-400'}`} />
                        <p className={darkMode ? 'text-gray-400' : 'text-gray-500'}>
                            No food entries for this day
                        </p>
                        <p className={`text-sm mt-1 ${darkMode ? 'text-gray-500' : 'text-gray-400'}`}>
                            Use the Food Scanner to log your meals
                        </p>
                    </div>
                ) : (
                    <div className="space-y-3">
                        {entries.map((entry) => (
                            <div
                                key={entry.id}
                                className={`flex items-center gap-4 p-4 rounded-xl border ${darkMode ? 'border-gray-700 bg-gray-700/50' : 'border-gray-200 bg-gray-50'
                                    }`}
                            >
                                <div className="flex-1">
                                    <h4 className={`font-semibold ${darkMode ? 'text-gray-100' : 'text-gray-900'}`}>
                                        {entry.food_name}
                                    </h4>
                                    <p className={`text-sm ${darkMode ? 'text-gray-400' : 'text-gray-600'}`}>
                                        {entry.serving_size} • {entry.time}
                                    </p>
                                </div>

                                <div className="text-right">
                                    <p className={`font-bold text-lg ${darkMode ? 'text-gray-100' : 'text-gray-900'}`}>
                                        {entry.calories} cal
                                    </p>
                                    <p className={`text-xs ${darkMode ? 'text-gray-400' : 'text-gray-500'}`}>
                                        P: {entry.macros?.protein || 0}g • C: {entry.macros?.carbohydrates || 0}g • F: {entry.macros?.fat || 0}g
                                    </p>
                                </div>

                                <button
                                    onClick={() => deleteEntry(entry.id)}
                                    className={`p-2 rounded-full transition-colors ${darkMode ? 'hover:bg-red-900/50 text-red-400' : 'hover:bg-red-50 text-red-500'
                                        }`}
                                >
                                    <Trash2 className="w-5 h-5" />
                                </button>
                            </div>
                        ))}
                    </div>
                )}
            </div>
        </div>
    );
}

function MacroCard({ label, value, goal, unit, color, darkMode }) {
    const percentage = Math.min(100, Math.round((value / goal) * 100));

    const colors = {
        purple: 'from-purple-500 to-pink-500',
        blue: 'from-blue-500 to-cyan-500',
        yellow: 'from-yellow-500 to-orange-500',
        red: 'from-red-500 to-pink-500',
        green: 'from-green-500 to-emerald-500',
    };

    return (
        <div className={`p-4 rounded-xl ${darkMode ? 'bg-gray-700' : 'bg-gray-100'}`}>
            <div className="flex items-center justify-between mb-2">
                <span className={`text-sm font-medium ${darkMode ? 'text-gray-400' : 'text-gray-600'}`}>
                    {label}
                </span>
                <span className={`text-xs ${darkMode ? 'text-gray-500' : 'text-gray-400'}`}>
                    {percentage}%
                </span>
            </div>

            <p className={`text-2xl font-bold ${darkMode ? 'text-gray-100' : 'text-gray-900'}`}>
                {value}{unit}
            </p>

            <div className={`h-2 mt-2 rounded-full overflow-hidden ${darkMode ? 'bg-gray-600' : 'bg-gray-300'}`}>
                <div
                    className={`h-full bg-gradient-to-r ${colors[color]} transition-all duration-500`}
                    style={{ width: `${percentage}%` }}
                />
            </div>

            <p className={`text-xs mt-1 ${darkMode ? 'text-gray-500' : 'text-gray-400'}`}>
                of {goal}{unit}
            </p>
        </div>
    );
}
