import { useState, useEffect } from 'react';
import { Pill, Clock, CheckCircle, AlertCircle, Plus, TrendingUp } from 'lucide-react';
import { useApp } from '../context/AppContext';
import { useAuth } from '../context/AuthContext';
import { medicationsApi, statsApi } from '../utils/api';

export default function HomePage() {
    const { darkMode, showMessage } = useApp();
    const { user } = useAuth();
    const [medications, setMedications] = useState([]);
    const [stats, setStats] = useState(null);
    const [dosesToday, setDosesToday] = useState([]);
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
        } catch (err) {
            console.error('Error fetching data:', err);
            // Initialize with safe defaults on error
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

    return (
        <div className="pb-24 animate-fade-in">
            {/* Hero Header */}
            <div className="relative overflow-hidden rounded-3xl p-8 md:p-12 mb-8">
                <div className={`absolute inset-0 ${darkMode
                    ? 'bg-gradient-to-br from-purple-900/50 via-gray-900 to-gray-900'
                    : 'bg-gradient-to-br from-purple-100 via-white to-white'
                    }`} />
                <div className="absolute top-0 right-0 w-64 h-64 bg-purple-500/20 rounded-full blur-3xl -mr-32 -mt-32" />
                <div className="absolute bottom-0 left-0 w-64 h-64 bg-pink-500/20 rounded-full blur-3xl -ml-32 -mb-32" />

                <div className="relative z-10">
                    <h1 className={`text-3xl md:text-4xl font-bold mb-2 ${darkMode ? 'text-gray-100' : 'text-gray-900'}`}>
                        {getTimeOfDay()}, {user?.name?.split(' ')[0] || 'there'}! 👋
                    </h1>
                    <p className={`text-lg ${darkMode ? 'text-gray-400' : 'text-gray-600'}`}>
                        Here's your health overview for today
                    </p>
                </div>
            </div>

            {/* Stats Cards */}
            <div className="grid grid-cols-2 md:grid-cols-4 gap-4 mb-8">
                <StatCard
                    label="Medications"
                    value={medications.length}
                    icon={Pill}
                    color="purple"
                    darkMode={darkMode}
                />
                <StatCard
                    label="Today's Doses"
                    value={dosesToday.length}
                    icon={Clock}
                    color="blue"
                    darkMode={darkMode}
                />
                <StatCard
                    label="Taken"
                    value={dosesToday.filter(d => d.taken).length}
                    icon={CheckCircle}
                    color="green"
                    darkMode={darkMode}
                />
                <StatCard
                    label="Adherence"
                    value={`${stats?.adherence_rate || 0}%`}
                    icon={TrendingUp}
                    color="pink"
                    darkMode={darkMode}
                />
            </div>

            {/* Today's Schedule */}
            <div className={`card ${darkMode ? 'bg-gray-800' : 'bg-white'} mb-8`}>
                <div className="flex items-center justify-between mb-6">
                    <h2 className={`text-xl font-bold ${darkMode ? 'text-gray-100' : 'text-gray-900'}`}>
                        Today's Medications
                    </h2>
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
                        <Pill className={`w-12 h-12 mx-auto mb-3 ${darkMode ? 'text-gray-600' : 'text-gray-400'}`} />
                        <p className={darkMode ? 'text-gray-400' : 'text-gray-500'}>No medications scheduled for today</p>
                        <button
                            className="mt-4 px-4 py-2 text-purple-500 font-medium hover:underline"
                            onClick={() => {/* navigate to scanner */ }}
                        >
                            + Add medication
                        </button>
                    </div>
                ) : (
                    <div className="space-y-3">
                        {dosesToday.map((dose, idx) => (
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

            {/* Quick Actions */}
            <div className="grid grid-cols-2 gap-4">
                <button className={`card ${darkMode ? 'bg-gray-800 hover:bg-gray-700' : 'bg-white hover:bg-gray-50'} text-center transition-colors`}>
                    <Plus className={`w-8 h-8 mx-auto mb-2 text-purple-500`} />
                    <span className={`font-semibold ${darkMode ? 'text-gray-100' : 'text-gray-900'}`}>Add Medication</span>
                </button>
                <button className={`card ${darkMode ? 'bg-gray-800 hover:bg-gray-700' : 'bg-white hover:bg-gray-50'} text-center transition-colors`}>
                    <TrendingUp className={`w-8 h-8 mx-auto mb-2 text-green-500`} />
                    <span className={`font-semibold ${darkMode ? 'text-gray-100' : 'text-gray-900'}`}>View Reports</span>
                </button>
            </div>
        </div>
    );
}

function StatCard({ label, value, icon: Icon, color, darkMode }) {
    const colors = {
        purple: 'from-purple-500 to-pink-500',
        blue: 'from-blue-500 to-cyan-500',
        green: 'from-green-500 to-emerald-500',
        pink: 'from-pink-500 to-rose-500',
    };

    return (
        <div className={`card ${darkMode ? 'bg-gray-800' : 'bg-white'}`}>
            <div className={`w-10 h-10 rounded-xl bg-gradient-to-br ${colors[color]} flex items-center justify-center mb-3`}>
                <Icon className="w-5 h-5 text-white" />
            </div>
            <p className={`text-2xl font-bold ${darkMode ? 'text-gray-100' : 'text-gray-900'}`}>{value}</p>
            <p className={`text-sm ${darkMode ? 'text-gray-400' : 'text-gray-500'}`}>{label}</p>
        </div>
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
