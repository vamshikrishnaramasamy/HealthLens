import { useState, useEffect } from 'react';
import { Pill, Clock, CheckCircle, Plus, TrendingUp, Leaf, Apple, Camera, Heart, Activity, Utensils } from 'lucide-react';
import { useApp } from '../context/AppContext';
import { useAuth } from '../context/AuthContext';
import { medicationsApi, statsApi, foodApi } from '../utils/api';

export default function HomePage() {
    const { darkMode, showMessage, setActiveTab } = useApp();
    const { user } = useAuth();
    const [medications, setMedications] = useState([]);
    const [stats, setStats] = useState(null);
    const [dosesToday, setDosesToday] = useState([]);
    const [nutritionToday, setNutritionToday] = useState({ calories: 0, meals: 0 });
    const [loading, setLoading] = useState(true);

    useEffect(() => {
        fetchData();
    }, []);

    async function fetchData() {
        setLoading(true);
        try {
            const [medsRes, statsRes, dosesRes] = await Promise.all([
                medicationsApi.getAll(),
                statsApi.getAdherence(),
                medicationsApi.getDosesToday(new Date().toISOString().split('T')[0])
            ]);

            if (medsRes.ok) {
                const data = await medsRes.json();
                setMedications(Array.isArray(data) ? data : []);
            }
            if (statsRes.ok) {
                const data = await statsRes.json();
                setStats(data);
            }
            if (dosesRes.ok) {
                const data = await dosesRes.json();
                setDosesToday(Array.isArray(data) ? data : []);
            }

            // Try to fetch nutrition data
            try {
                const today = new Date().toISOString().split('T')[0];
                const nutritionRes = await foodApi.getDailySummary(today);
                if (nutritionRes.ok) {
                    const data = await nutritionRes.json();
                    setNutritionToday({
                        calories: data.totals?.calories || 0,
                        meals: data.count || 0
                    });
                }
            } catch (e) {
                // Nutrition API might not have data yet
                console.log('Nutrition fetch error:', e);
            }
        } catch (err) {
            console.error('Error fetching data:', err);
            setMedications([]);
            setDosesToday([]);
        } finally {
            setLoading(false);
        }
    }

    async function takeDose(medId, timeSlot) {
        const today = new Date().toISOString().split('T')[0];
        const res = await medicationsApi.takeDose(medId, timeSlot, today);
        if (res.ok) {
            showMessage('✅ Dose marked as taken!', 'success');
            fetchData();
        }
    }

    const getTimeOfDay = () => {
        const hour = new Date().getHours();
        if (hour < 12) return 'Good morning';
        if (hour < 17) return 'Good afternoon';
        return 'Good evening';
    };

    const dosesTaken = dosesToday.filter(d => d.taken).length;
    const dosesTotal = dosesToday.length;

    return (
        <div className="pb-24 animate-fade-in">
            {/* Hero Header */}
            <div className="relative overflow-hidden rounded-3xl p-8 md:p-12 mb-8">
                <div className={`absolute inset-0 ${darkMode
                    ? 'bg-gradient-to-br from-emerald-900/40 via-purple-900/30 to-gray-900'
                    : 'bg-gradient-to-br from-emerald-50 via-purple-50 to-white'
                    }`} />
                <div className="absolute top-0 right-0 w-64 h-64 bg-emerald-500/20 rounded-full blur-3xl -mr-32 -mt-32" />
                <div className="absolute bottom-0 left-0 w-64 h-64 bg-purple-500/20 rounded-full blur-3xl -ml-32 -mb-32" />
                <div className="absolute top-1/2 right-1/4 w-32 h-32 bg-pink-500/15 rounded-full blur-2xl" />

                <div className="relative z-10">
                    <div className="flex items-center gap-3 mb-2">
                        <Heart className={`w-8 h-8 ${darkMode ? 'text-emerald-400' : 'text-emerald-600'}`} />
                        <span className={`text-sm font-medium px-3 py-1 rounded-full ${darkMode ? 'bg-emerald-900/50 text-emerald-300' : 'bg-emerald-100 text-emerald-700'}`}>
                            Your Health Dashboard
                        </span>
                    </div>
                    <h1 className={`text-3xl md:text-4xl font-bold mb-2 ${darkMode ? 'text-gray-100' : 'text-gray-900'}`}>
                        {getTimeOfDay()}, {user?.name?.split(' ')[0] || 'there'}! 👋
                    </h1>
                    <p className={`text-lg ${darkMode ? 'text-gray-400' : 'text-gray-600'}`}>
                        Track your medications, nutrition, and wellness all in one place
                    </p>
                </div>
            </div>

            {/* Dual Progress Cards */}
            <div className="grid grid-cols-1 md:grid-cols-2 gap-4 mb-8">
                {/* Medication Progress */}
                <div className={`card ${darkMode ? 'bg-gray-800' : 'bg-white'} relative overflow-hidden`}>
                    <div className="absolute top-0 right-0 w-24 h-24 bg-purple-500/10 rounded-full -mr-8 -mt-8" />
                    <div className="relative">
                        <div className="flex items-center gap-3 mb-4">
                            <div className="w-12 h-12 rounded-xl bg-gradient-to-br from-purple-500 to-pink-500 flex items-center justify-center">
                                <Pill className="w-6 h-6 text-white" />
                            </div>
                            <div>
                                <h3 className={`font-bold ${darkMode ? 'text-gray-100' : 'text-gray-900'}`}>Medications</h3>
                                <p className={`text-sm ${darkMode ? 'text-gray-400' : 'text-gray-500'}`}>Today's progress</p>
                            </div>
                        </div>

                        <div className="flex items-end gap-4">
                            <div className="flex-1">
                                <div className={`h-3 rounded-full overflow-hidden ${darkMode ? 'bg-gray-700' : 'bg-gray-200'}`}>
                                    <div
                                        className="h-full bg-gradient-to-r from-purple-500 to-pink-500 rounded-full transition-all duration-500"
                                        style={{ width: `${dosesTotal > 0 ? (dosesTaken / dosesTotal) * 100 : 0}%` }}
                                    />
                                </div>
                                <p className={`text-sm mt-2 ${darkMode ? 'text-gray-400' : 'text-gray-500'}`}>
                                    {dosesTaken} of {dosesTotal} doses taken
                                </p>
                            </div>
                            <span className={`text-3xl font-bold ${darkMode ? 'text-purple-400' : 'text-purple-600'}`}>
                                {dosesTotal > 0 ? Math.round((dosesTaken / dosesTotal) * 100) : 0}%
                            </span>
                        </div>
                    </div>
                </div>

                {/* Nutrition Progress */}
                <div className={`card ${darkMode ? 'bg-gray-800' : 'bg-white'} relative overflow-hidden`}>
                    <div className="absolute top-0 right-0 w-24 h-24 bg-emerald-500/10 rounded-full -mr-8 -mt-8" />
                    <div className="relative">
                        <div className="flex items-center gap-3 mb-4">
                            <div className="w-12 h-12 rounded-xl bg-gradient-to-br from-emerald-500 to-green-500 flex items-center justify-center">
                                <Apple className="w-6 h-6 text-white" />
                            </div>
                            <div>
                                <h3 className={`font-bold ${darkMode ? 'text-gray-100' : 'text-gray-900'}`}>Nutrition</h3>
                                <p className={`text-sm ${darkMode ? 'text-gray-400' : 'text-gray-500'}`}>Today's intake</p>
                            </div>
                        </div>

                        <div className="flex items-end gap-4">
                            <div className="flex-1">
                                <div className={`h-3 rounded-full overflow-hidden ${darkMode ? 'bg-gray-700' : 'bg-gray-200'}`}>
                                    <div
                                        className="h-full bg-gradient-to-r from-emerald-500 to-green-500 rounded-full transition-all duration-500"
                                        style={{ width: `${Math.min((nutritionToday.calories / 2000) * 100, 100)}%` }}
                                    />
                                </div>
                                <p className={`text-sm mt-2 ${darkMode ? 'text-gray-400' : 'text-gray-500'}`}>
                                    {nutritionToday.calories} of 2,000 cal goal
                                </p>
                            </div>
                            <span className={`text-3xl font-bold ${darkMode ? 'text-emerald-400' : 'text-emerald-600'}`}>
                                {nutritionToday.meals}
                            </span>
                            <span className={`text-sm ${darkMode ? 'text-gray-400' : 'text-gray-500'} mb-1`}>meals</span>
                        </div>
                    </div>
                </div>
            </div>

            {/* Quick Stats */}
            <div className="grid grid-cols-4 gap-3 mb-8">
                <MiniStat icon={Pill} value={medications.length} label="Meds" color="purple" darkMode={darkMode} />
                <MiniStat icon={Clock} value={dosesTotal} label="Doses" color="blue" darkMode={darkMode} />
                <MiniStat icon={Utensils} value={nutritionToday.meals} label="Meals" color="green" darkMode={darkMode} />
                <MiniStat icon={Activity} value={`${stats?.adherence_rate || 0}%`} label="Score" color="pink" darkMode={darkMode} />
            </div>

            {/* Today's Schedule */}
            <div className={`card ${darkMode ? 'bg-gray-800' : 'bg-white'} mb-8`}>
                <div className="flex items-center justify-between mb-6">
                    <div className="flex items-center gap-2">
                        <Clock className={`w-5 h-5 ${darkMode ? 'text-purple-400' : 'text-purple-600'}`} />
                        <h2 className={`text-xl font-bold ${darkMode ? 'text-gray-100' : 'text-gray-900'}`}>
                            Today's Schedule
                        </h2>
                    </div>
                    <span className={`text-sm ${darkMode ? 'text-gray-400' : 'text-gray-500'}`}>
                        {new Date().toLocaleDateString('en-US', { weekday: 'long', month: 'short', day: 'numeric' })}
                    </span>
                </div>

                {loading ? (
                    <div className="text-center py-8">
                        <div className="animate-spin w-8 h-8 border-4 border-purple-500 border-t-transparent rounded-full mx-auto" />
                    </div>
                ) : dosesToday.length === 0 ? (
                    <div className="text-center py-8">
                        <div className={`w-16 h-16 mx-auto mb-4 rounded-full flex items-center justify-center ${darkMode ? 'bg-gray-700' : 'bg-gray-100'}`}>
                            <CheckCircle className={`w-8 h-8 ${darkMode ? 'text-green-400' : 'text-green-500'}`} />
                        </div>
                        <p className={`font-medium ${darkMode ? 'text-gray-300' : 'text-gray-700'}`}>All caught up!</p>
                        <p className={`text-sm ${darkMode ? 'text-gray-400' : 'text-gray-500'}`}>No medications scheduled for today</p>
                    </div>
                ) : (
                    <div className="space-y-3">
                        {dosesToday.slice(0, 4).map((dose, idx) => (
                            <DoseCard
                                key={idx}
                                dose={dose}
                                onTake={() => takeDose(dose.medication_id, dose.time_slot)}
                                darkMode={darkMode}
                            />
                        ))}
                        {dosesToday.length > 4 && (
                            <button className={`w-full text-center py-2 text-sm font-medium ${darkMode ? 'text-purple-400' : 'text-purple-600'}`}>
                                View all {dosesToday.length} doses →
                            </button>
                        )}
                    </div>
                )}
            </div>

            {/* Quick Actions */}
            <h3 className={`text-lg font-bold mb-4 ${darkMode ? 'text-gray-100' : 'text-gray-900'}`}>Quick Actions</h3>
            <div className="grid grid-cols-2 md:grid-cols-4 gap-4">
                <QuickAction
                    icon={Camera}
                    label="Scan Pill"
                    sublabel="Identify medication"
                    color="purple"
                    darkMode={darkMode}
                    onClick={() => setActiveTab?.('scanner')}
                />
                <QuickAction
                    icon={Apple}
                    label="Scan Food"
                    sublabel="Track nutrition"
                    color="green"
                    darkMode={darkMode}
                    onClick={() => setActiveTab?.('nutrition')}
                />
                <QuickAction
                    icon={Plus}
                    label="Add Med"
                    sublabel="New medication"
                    color="blue"
                    darkMode={darkMode}
                    onClick={() => setActiveTab?.('scanner')}
                />
                <QuickAction
                    icon={TrendingUp}
                    label="Reports"
                    sublabel="View analytics"
                    color="pink"
                    darkMode={darkMode}
                    onClick={() => setActiveTab?.('profile')}
                />
            </div>
        </div>
    );
}

function MiniStat({ icon: Icon, value, label, color, darkMode }) {
    const colors = {
        purple: 'text-purple-500',
        blue: 'text-blue-500',
        green: 'text-emerald-500',
        pink: 'text-pink-500',
    };

    return (
        <div className={`text-center p-3 rounded-xl ${darkMode ? 'bg-gray-800' : 'bg-white'} shadow-sm`}>
            <Icon className={`w-5 h-5 mx-auto mb-1 ${colors[color]}`} />
            <p className={`text-lg font-bold ${darkMode ? 'text-gray-100' : 'text-gray-900'}`}>{value}</p>
            <p className={`text-xs ${darkMode ? 'text-gray-400' : 'text-gray-500'}`}>{label}</p>
        </div>
    );
}

function QuickAction({ icon: Icon, label, sublabel, color, darkMode, onClick }) {
    const colors = {
        purple: 'from-purple-500 to-pink-500',
        green: 'from-emerald-500 to-green-500',
        blue: 'from-blue-500 to-cyan-500',
        pink: 'from-pink-500 to-rose-500',
    };

    return (
        <button
            onClick={onClick}
            className={`card ${darkMode ? 'bg-gray-800 hover:bg-gray-700' : 'bg-white hover:bg-gray-50'} text-center transition-all hover:scale-105`}
        >
            <div className={`w-12 h-12 mx-auto mb-3 rounded-xl bg-gradient-to-br ${colors[color]} flex items-center justify-center`}>
                <Icon className="w-6 h-6 text-white" />
            </div>
            <span className={`font-semibold block ${darkMode ? 'text-gray-100' : 'text-gray-900'}`}>{label}</span>
            <span className={`text-xs ${darkMode ? 'text-gray-400' : 'text-gray-500'}`}>{sublabel}</span>
        </button>
    );
}

function DoseCard({ dose, onTake, darkMode }) {
    return (
        <div className={`flex items-center gap-4 p-4 rounded-xl border transition-all ${dose.taken
            ? darkMode ? 'border-green-800 bg-green-900/20' : 'border-green-200 bg-green-50'
            : darkMode ? 'border-gray-700 bg-gray-700/50' : 'border-gray-200 bg-gray-50'
            }`}>
            <div className={`w-12 h-12 rounded-xl flex items-center justify-center ${dose.taken
                ? 'bg-green-500'
                : 'bg-gradient-to-br from-purple-500 to-pink-500'
                }`}>
                {dose.taken ? (
                    <CheckCircle className="w-6 h-6 text-white" />
                ) : (
                    <Pill className="w-6 h-6 text-white" />
                )}
            </div>

            <div className="flex-1">
                <h3 className={`font-semibold ${darkMode ? 'text-gray-100' : 'text-gray-900'}`}>
                    {dose.medication_name}
                </h3>
                <p className={`text-sm ${darkMode ? 'text-gray-400' : 'text-gray-500'}`}>
                    {dose.dosage} • {dose.time_slot}
                </p>
            </div>

            {!dose.taken && (
                <button
                    onClick={onTake}
                    className="px-4 py-2 bg-gradient-to-r from-purple-500 to-pink-500 text-white rounded-xl font-medium hover:scale-105 transition-transform"
                >
                    Take
                </button>
            )}

            {dose.taken && (
                <span className="text-green-500 font-medium text-sm">✓ Taken</span>
            )}
        </div>
    );
}
