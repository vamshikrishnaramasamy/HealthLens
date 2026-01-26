import { useState, useEffect } from 'react';
import { Pill, Clock, CheckCircle, Plus, TrendingUp, Apple, Camera, Heart, Activity, Utensils } from 'lucide-react';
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
        <div className="pb-24 animate-fade-in space-y-8">
            {/* Hero Header - Modern Teal/Slate Gradient */}
            <div className="relative overflow-hidden rounded-3xl p-8 md:p-10 shadow-lg">
                <div className={`absolute inset-0 ${darkMode
                    ? 'bg-gradient-to-br from-teal-900/60 via-slate-900 to-slate-900'
                    : 'bg-gradient-to-br from-teal-50 via-cyan-50 to-white'
                    }`} />
                {/* Abstract subtle shapes */}
                <div className="absolute top-0 right-0 w-64 h-64 bg-teal-500/10 rounded-full blur-3xl -mr-32 -mt-32" />
                <div className="absolute bottom-0 left-0 w-64 h-64 bg-cyan-500/10 rounded-full blur-3xl -ml-32 -mb-32" />

                <div className="relative z-10">
                    <div className="flex items-center gap-3 mb-3">
                        <Heart className={`w-6 h-6 ${darkMode ? 'text-teal-400' : 'text-teal-600'}`} fill={darkMode ? "#2dd4bf" : "#0d9488"} fillOpacity={0.2} />
                        <span className={`text-xs font-semibold uppercase tracking-wider px-3 py-1 rounded-full ${darkMode ? 'bg-teal-900/30 text-teal-300 border border-teal-800' : 'bg-teal-100 text-teal-700 border border-teal-200'}`}>
                            Health Dashboard
                        </span>
                    </div>
                    <h1 className={`text-3xl md:text-4xl font-bold mb-2 tracking-tight ${darkMode ? 'text-slate-100' : 'text-slate-800'}`}>
                        {getTimeOfDay()}, {user?.name?.split(' ')[0] || 'there'}!
                    </h1>
                    <p className={`text-lg font-medium ${darkMode ? 'text-slate-400' : 'text-slate-500'}`}>
                        Here's your daily wellness overview
                    </p>
                </div>
            </div>

            {/* Dual Progress Section */}
            <div className="grid grid-cols-1 md:grid-cols-2 gap-6">
                {/* Medication Progress */}
                <div className={`card group cursor-pointer hover:border-teal-200 dark:hover:border-teal-800 ${darkMode ? 'bg-slate-800' : 'bg-white'}`}>
                    <div className="flex items-center justify-between mb-6">
                        <div className="flex items-center gap-4">
                            <div className="w-12 h-12 rounded-2xl bg-teal-50 dark:bg-teal-900/20 flex items-center justify-center text-teal-600 dark:text-teal-400">
                                <Pill className="w-6 h-6" />
                            </div>
                            <div>
                                <h3 className={`font-bold text-lg ${darkMode ? 'text-slate-100' : 'text-slate-800'}`}>Medications</h3>
                                <p className={`text-sm ${darkMode ? 'text-slate-400' : 'text-slate-500'}`}>Daily adherence</p>
                            </div>
                        </div>
                        <div className={`text-2xl font-bold ${darkMode ? 'text-teal-400' : 'text-teal-600'}`}>
                            {dosesTotal > 0 ? Math.round((dosesTaken / dosesTotal) * 100) : 0}%
                        </div>
                    </div>

                    <div className={`h-2.5 rounded-full overflow-hidden ${darkMode ? 'bg-slate-700' : 'bg-slate-100'}`}>
                        <div
                            className="h-full bg-teal-500 rounded-full transition-all duration-1000 ease-out"
                            style={{ width: `${dosesTotal > 0 ? (dosesTaken / dosesTotal) * 100 : 0}%` }}
                        />
                    </div>
                    <div className="mt-4 flex justify-between text-sm">
                        <span className={darkMode ? 'text-slate-400' : 'text-slate-500'}>{dosesTaken}/{dosesTotal} taken</span>
                        <span className="text-teal-600 dark:text-teal-400 font-medium cursor-pointer" onClick={() => setActiveTab?.('scanner')}>+ Add Dose</span>
                    </div>
                </div>

                {/* Nutrition Progress */}
                <div className={`card group cursor-pointer hover:border-emerald-200 dark:hover:border-emerald-800 ${darkMode ? 'bg-slate-800' : 'bg-white'}`}>
                    <div className="flex items-center justify-between mb-6">
                        <div className="flex items-center gap-4">
                            <div className="w-12 h-12 rounded-2xl bg-emerald-50 dark:bg-emerald-900/20 flex items-center justify-center text-emerald-600 dark:text-emerald-400">
                                <Apple className="w-6 h-6" />
                            </div>
                            <div>
                                <h3 className={`font-bold text-lg ${darkMode ? 'text-slate-100' : 'text-slate-800'}`}>Nutrition</h3>
                                <p className={`text-sm ${darkMode ? 'text-slate-400' : 'text-slate-500'}`}>Calorie goal</p>
                            </div>
                        </div>
                        <div className={`text-2xl font-bold ${darkMode ? 'text-emerald-400' : 'text-emerald-600'}`}>
                            {nutritionToday.meals} <span className="text-sm font-normal text-slate-400">meals</span>
                        </div>
                    </div>

                    <div className={`h-2.5 rounded-full overflow-hidden ${darkMode ? 'bg-slate-700' : 'bg-slate-100'}`}>
                        <div
                            className="h-full bg-emerald-500 rounded-full transition-all duration-1000 ease-out"
                            style={{ width: `${Math.min((nutritionToday.calories / 2000) * 100, 100)}%` }}
                        />
                    </div>
                    <div className="mt-4 flex justify-between text-sm">
                        <span className={darkMode ? 'text-slate-400' : 'text-slate-500'}>{nutritionToday.calories} / 2,000 kcal</span>
                        <span className="text-emerald-600 dark:text-emerald-400 font-medium cursor-pointer" onClick={() => setActiveTab?.('nutrition')}>View Log</span>
                    </div>
                </div>
            </div>

            {/* Quick Stats Grid */}
            <div className="grid grid-cols-2 md:grid-cols-4 gap-4">
                <MiniStat icon={Pill} value={medications.length} label="Active Meds" color="teal" darkMode={darkMode} />
                <MiniStat icon={Clock} value={dosesTotal} label="Total Doses" color="cyan" darkMode={darkMode} />
                <MiniStat icon={Utensils} value={nutritionToday.meals} label="Meals Logged" color="emerald" darkMode={darkMode} />
                <MiniStat icon={Activity} value={`${stats?.adherence_rate || 0}%`} label="Health Score" color="indigo" darkMode={darkMode} />
            </div>

            {/* Today's Schedule */}
            <div className="space-y-4">
                <div className="flex items-center justify-between px-1">
                    <h2 className={`text-xl font-bold ${darkMode ? 'text-slate-100' : 'text-slate-800'}`}>
                        Today's Schedule
                    </h2>
                    <span className={`text-sm font-medium ${darkMode ? 'text-teal-400' : 'text-teal-600'}`}>
                        {new Date().toLocaleDateString('en-US', { weekday: 'long', month: 'short', day: 'numeric' })}
                    </span>
                </div>

                {loading ? (
                    <div className="py-12 text-center">
                        <div className="animate-spin w-8 h-8 border-2 border-teal-500 border-t-transparent rounded-full mx-auto" />
                    </div>
                ) : dosesToday.length === 0 ? (
                    <div className={`card text-center py-12 border-dashed border-2 ${darkMode ? 'border-slate-700' : 'border-slate-200'}`}>
                        <div className={`w-16 h-16 mx-auto mb-4 rounded-full flex items-center justify-center ${darkMode ? 'bg-slate-800' : 'bg-slate-50'}`}>
                            <CheckCircle className={`w-8 h-8 ${darkMode ? 'text-slate-600' : 'text-slate-300'}`} />
                        </div>
                        <p className={`font-medium ${darkMode ? 'text-slate-300' : 'text-slate-600'}`}>No medications scheduled</p>
                        <p className={`text-sm ${darkMode ? 'text-slate-500' : 'text-slate-400'}`}>You're all caught up for today!</p>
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
                    </div>
                )}
            </div>

            {/* Action Grid */}
            <div>
                <h2 className={`text-xl font-bold mb-4 px-1 ${darkMode ? 'text-slate-100' : 'text-slate-800'}`}>Quick Actions</h2>
                <div className="grid grid-cols-2 md:grid-cols-4 gap-4">
                    <QuickAction
                        icon={Camera}
                        label="Scan Pill"
                        sublabel="Analyze meds"
                        color="teal"
                        darkMode={darkMode}
                        onClick={() => setActiveTab?.('scanner')}
                    />
                    <QuickAction
                        icon={Apple}
                        label="Scan Food"
                        sublabel="Track calories"
                        color="emerald"
                        darkMode={darkMode}
                        onClick={() => setActiveTab?.('nutrition')}
                    />
                    <QuickAction
                        icon={Plus}
                        label="Add Med"
                        sublabel="Manual entry"
                        color="cyan"
                        darkMode={darkMode}
                        onClick={() => setActiveTab?.('scanner')}
                    />
                    <QuickAction
                        icon={TrendingUp}
                        label="Reports"
                        sublabel="See trends"
                        color="indigo"
                        darkMode={darkMode}
                        onClick={() => setActiveTab?.('profile')}
                    />
                </div>
            </div>
        </div>
    );
}

function MiniStat({ icon: Icon, value, label, color, darkMode }) {
    const colors = {
        teal: 'text-teal-600 dark:text-teal-400 bg-teal-50 dark:bg-teal-900/20',
        cyan: 'text-cyan-600 dark:text-cyan-400 bg-cyan-50 dark:bg-cyan-900/20',
        emerald: 'text-emerald-600 dark:text-emerald-400 bg-emerald-50 dark:bg-emerald-900/20',
        indigo: 'text-indigo-600 dark:text-indigo-400 bg-indigo-50 dark:bg-indigo-900/20',
    };

    return (
        <div className={`card p-4 flex flex-col items-center justify-center text-center transition-all hover:scale-[1.02]`}>
            <div className={`p-2 rounded-xl mb-2 ${colors[color].split(' ').slice(2).join(' ')}`}>
                <Icon className={`w-5 h-5 ${colors[color].split(' ').slice(0, 2).join(' ')}`} />
            </div>
            <p className={`text-xl font-bold mb-0.5 ${darkMode ? 'text-slate-100' : 'text-slate-800'}`}>{value}</p>
            <p className={`text-xs font-medium ${darkMode ? 'text-slate-400' : 'text-slate-500'}`}>{label}</p>
        </div>
    );
}

function QuickAction({ icon: Icon, label, sublabel, color, darkMode, onClick }) {
    const colorStyles = {
        teal: 'bg-teal-50 text-teal-600 dark:bg-teal-900/20 dark:text-teal-400',
        emerald: 'bg-emerald-50 text-emerald-600 dark:bg-emerald-900/20 dark:text-emerald-400',
        cyan: 'bg-cyan-50 text-cyan-600 dark:bg-cyan-900/20 dark:text-cyan-400',
        indigo: 'bg-indigo-50 text-indigo-600 dark:bg-indigo-900/20 dark:text-indigo-400',
    };

    return (
        <button
            onClick={onClick}
            className={`card p-4 text-left transition-all hover:scale-[1.02] hover:border-slate-300 dark:hover:border-slate-600 group`}
        >
            <div className={`w-10 h-10 rounded-xl mb-3 flex items-center justify-center ${colorStyles[color]}`}>
                <Icon className="w-5 h-5" />
            </div>
            <span className={`block font-semibold mb-0.5 ${darkMode ? 'text-slate-100' : 'text-slate-800'}`}>{label}</span>
            <span className={`text-xs ${darkMode ? 'text-slate-400' : 'text-slate-500'}`}>{sublabel}</span>
        </button>
    );
}

function DoseCard({ dose, onTake, darkMode }) {
    return (
        <div className={`flex items-center gap-4 p-4 rounded-2xl border transition-all ${dose.taken
            ? darkMode ? 'border-teal-900/50 bg-teal-900/20' : 'border-teal-100 bg-teal-50'
            : darkMode ? 'border-slate-700 bg-slate-800' : 'border-slate-100 bg-white'
            }`}>
            <div className={`w-12 h-12 rounded-xl flex items-center justify-center transition-colors ${dose.taken
                ? 'bg-teal-500 text-white'
                : darkMode ? 'bg-slate-700 text-slate-400' : 'bg-slate-100 text-slate-400'
                }`}>
                {dose.taken ? (
                    <CheckCircle className="w-6 h-6" />
                ) : (
                    <Pill className="w-6 h-6" />
                )}
            </div>

            <div className="flex-1">
                <h3 className={`font-semibold ${darkMode ? 'text-slate-100' : 'text-slate-900'}`}>
                    {dose.medication_name}
                </h3>
                <p className={`text-sm ${darkMode ? 'text-slate-400' : 'text-slate-500'}`}>
                    {dose.dosage} • {dose.time_slot}
                </p>
            </div>

            {!dose.taken && (
                <button
                    onClick={onTake}
                    className="px-5 py-2 bg-teal-600 hover:bg-teal-700 active:bg-teal-800 text-white rounded-xl text-sm font-medium transition-colors shadow-sm"
                >
                    Take
                </button>
            )}

            {dose.taken && (
                <span className="text-teal-600 dark:text-teal-400 font-medium text-sm flex items-center gap-1">
                    <CheckCircle className="w-4 h-4" /> Taken
                </span>
            )}
        </div>
    );
}
