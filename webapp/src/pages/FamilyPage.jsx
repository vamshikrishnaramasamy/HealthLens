import { useState, useEffect } from 'react';
import { Users, UserPlus, Shield, Heart, Activity, ChevronRight, AlertCircle, CheckCircle, Clock } from 'lucide-react';
import { useAuth } from '../context/AuthContext';
import { useApp } from '../context/AppContext';
import { familyApi } from '../utils/api';

export default function FamilyPage() {
    const { darkMode, showMessage } = useApp();
    const [members, setMembers] = useState([]);
    const [loading, setLoading] = useState(true);
    const [showAddMember, setShowAddMember] = useState(false);

    // Form State
    const [form, setForm] = useState({
        name: '',
        email: '',
        relationship: '',
        access_code: ''
    });

    useEffect(() => {
        fetchData();
    }, []);

    async function fetchData() {
        setLoading(true);
        try {
            const res = await familyApi.getMembers();
            if (res.ok) {
                const data = await res.json();
                setMembers(data.family_members || []);
            }
        } catch (err) {
            console.error('Error fetching family:', err);
            showMessage('Failed to load family members', 'error');
        } finally {
            setLoading(false);
        }
    }

    async function handleAddMember(e) {
        e.preventDefault();

        if (!form.name || !form.email || !form.relationship || !form.access_code) {
            showMessage('All fields are required', 'error');
            return;
        }

        try {
            const res = await familyApi.addMember(form);
            const data = await res.json();

            if (res.ok) {
                showMessage(data.message || 'Family member added!', 'success');
                setShowAddMember(false);
                setForm({ name: '', email: '', relationship: '', access_code: '' });
                fetchData();
            } else {
                showMessage(data.error || 'Failed to add member', 'error');
            }
        } catch (err) {
            showMessage('Network error', 'error');
        }
    }

    async function handleRemoveMember(id, name) {
        if (!confirm(`Are you sure you want to remove ${name} from your family network?`)) return;

        try {
            const res = await familyApi.removeMember(id);
            if (res.ok) {
                setMembers(members.filter(m => m.id !== id));
                showMessage('Family member removed', 'success');
            } else {
                showMessage('Failed to remove member', 'error');
            }
        } catch (err) {
            showMessage('Network error', 'error');
        }
    }

    return (
        <div className="pb-24 animate-fade-in space-y-6">
            {/* Header */}
            <div className="flex items-center justify-between">
                <div>
                    <h1 className={`text-2xl font-bold ${darkMode ? 'text-gray-100' : 'text-gray-900'}`}>Family Network</h1>
                    <p className={`text-sm ${darkMode ? 'text-gray-400' : 'text-gray-500'}`}>
                        Manage prescriptions for your loved ones
                    </p>
                </div>
                <button
                    onClick={() => setShowAddMember(!showAddMember)}
                    className="p-3 bg-purple-500 text-white rounded-xl shadow-lg hover:bg-purple-600 transition-colors"
                >
                    {showAddMember ? <Users className="w-6 h-6" /> : <UserPlus className="w-6 h-6" />}
                </button>
            </div>

            {/* Verification Warning */}
            <div className={`p-4 rounded-xl border-l-4 border-blue-500 ${darkMode ? 'bg-blue-900/20' : 'bg-blue-50'}`}>
                <div className="flex gap-3">
                    <Shield className="w-5 h-5 text-blue-500 flex-shrink-0 mt-0.5" />
                    <div>
                        <h4 className={`text-sm font-bold ${darkMode ? 'text-blue-200' : 'text-blue-800'}`}>
                            Privacy First Security
                        </h4>
                        <p className={`text-xs mt-1 ${darkMode ? 'text-gray-400' : 'text-gray-600'}`}>
                            To add a family member, they must first create a Health Lens account and generate an
                            <span className="font-mono font-bold mx-1">Access Code</span>
                            from their Profile page.
                        </p>
                    </div>
                </div>
            </div>

            {/* Add Member Form */}
            {showAddMember && (
                <div className={`card ${darkMode ? 'bg-gray-800' : 'bg-white'} animate-slide-up`}>
                    <h3 className={`font-bold mb-4 ${darkMode ? 'text-gray-100' : 'text-gray-900'}`}>Add Family Member</h3>
                    <form onSubmit={handleAddMember} className="space-y-4">
                        <div className="grid grid-cols-2 gap-4">
                            <div className="space-y-1">
                                <label className={`text-xs font-medium ${darkMode ? 'text-gray-400' : 'text-gray-500'}`}>Full Name</label>
                                <input
                                    type="text"
                                    value={form.name}
                                    onChange={e => setForm({ ...form, name: e.target.value })}
                                    className="input"
                                    placeholder="e.g. John Doe"
                                    required
                                />
                            </div>
                            <div className="space-y-1">
                                <label className={`text-xs font-medium ${darkMode ? 'text-gray-400' : 'text-gray-500'}`}>Relationship</label>
                                <select
                                    value={form.relationship}
                                    onChange={e => setForm({ ...form, relationship: e.target.value })}
                                    className="input"
                                    required
                                >
                                    <option value="">Select...</option>
                                    <option value="Parent">Parent</option>
                                    <option value="Child">Child</option>
                                    <option value="Spouse">Spouse</option>
                                    <option value="Grandparent">Grandparent</option>
                                    <option value="Sibling">Sibling</option>
                                    <option value="Other">Other</option>
                                </select>
                            </div>
                        </div>

                        <div className="space-y-1">
                            <label className={`text-xs font-medium ${darkMode ? 'text-gray-400' : 'text-gray-500'}`}>Email Address</label>
                            <input
                                type="email"
                                value={form.email}
                                onChange={e => setForm({ ...form, email: e.target.value })}
                                className="input"
                                placeholder="Their registered email"
                                required
                            />
                        </div>

                        <div className="space-y-1">
                            <label className={`text-xs font-medium ${darkMode ? 'text-gray-400' : 'text-gray-500'}`}>Access Code</label>
                            <input
                                type="text"
                                value={form.access_code}
                                onChange={e => setForm({ ...form, access_code: e.target.value.toUpperCase() })}
                                className="input font-mono tracking-widest uppercase"
                                placeholder="******"
                                maxLength={6}
                                required
                            />
                            <p className="text-xs text-blue-500 mt-1">Ask them to generate this in their Profile</p>
                        </div>

                        <div className="flex gap-3 pt-2">
                            <button type="submit" className="btn-primary flex-1 py-3">
                                Send Request
                            </button>
                            <button
                                type="button"
                                onClick={() => setShowAddMember(false)}
                                className={`px-4 rounded-xl font-medium transition-colors ${darkMode ? 'bg-gray-700 hover:bg-gray-600 text-gray-300' : 'bg-gray-100 hover:bg-gray-200 text-gray-600'}`}
                            >
                                Cancel
                            </button>
                        </div>
                    </form>
                </div>
            )}

            {/* Members List */}
            {loading ? (
                <div className="flex justify-center py-12">
                    <div className="animate-spin w-8 h-8 border-4 border-purple-500 border-t-transparent rounded-full" />
                </div>
            ) : members.length === 0 ? (
                <div className="text-center py-12 opacity-60">
                    <Users className={`w-16 h-16 mx-auto mb-4 ${darkMode ? 'text-gray-700' : 'text-gray-300'}`} />
                    <p className={`text-lg font-medium ${darkMode ? 'text-gray-400' : 'text-gray-500'}`}>No family members yet</p>
                    <p className={`text-sm ${darkMode ? 'text-gray-500' : 'text-gray-400'}`}>Tap the + button to connect with your family</p>
                </div>
            ) : (
                <div className="space-y-4">
                    {members.map(member => (
                        <div key={member.id} className={`card relative overflow-hidden ${darkMode ? 'bg-gray-800' : 'bg-white'}`}>
                            <div className="flex items-start justify-between">
                                <div className="flex gap-4">
                                    <div className="relative">
                                        <div className="w-14 h-14 rounded-full bg-gradient-to-br from-blue-400 to-indigo-500 flex items-center justify-center text-2xl shadow-md">
                                            {member.avatar || member.name.charAt(0)}
                                        </div>
                                        <div className={`absolute -bottom-1 -right-1 w-5 h-5 rounded-full border-2 ${darkMode ? 'border-gray-800' : 'border-white'} flex items-center justify-center ${member.email_confirmed ? 'bg-green-500' : 'bg-yellow-500'}`}>
                                            {member.email_confirmed ? <CheckCircle className="w-3 h-3 text-white" /> : <Clock className="w-3 h-3 text-white" />}
                                        </div>
                                    </div>

                                    <div>
                                        <h3 className={`text-lg font-bold ${darkMode ? 'text-gray-100' : 'text-gray-900'}`}>{member.name}</h3>
                                        <p className={`text-sm ${darkMode ? 'text-gray-400' : 'text-gray-500'}`}>{member.relationship}</p>

                                        {!member.email_confirmed && (
                                            <p className="text-xs text-yellow-500 mt-1 font-medium bg-yellow-500/10 px-2 py-0.5 rounded-md inline-block">
                                                Pending Confirmation
                                            </p>
                                        )}

                                        {member.email_confirmed && member.connection_completed && (
                                            <div className="flex items-center gap-4 mt-2">
                                                <div className="text-center">
                                                    <span className={`block text-xs uppercase font-bold ${darkMode ? 'text-gray-500' : 'text-gray-400'}`}>Meds</span>
                                                    <span className={`block font-bold ${darkMode ? 'text-gray-200' : 'text-gray-700'}`}>{member.medication_count || 0}</span>
                                                </div>
                                                <div className="text-center">
                                                    <span className={`block text-xs uppercase font-bold ${darkMode ? 'text-gray-500' : 'text-gray-400'}`}>Adherence</span>
                                                    <span className={`block font-bold ${member.adherence_rate >= 80 ? 'text-green-500' : member.adherence_rate >= 50 ? 'text-orange-500' : 'text-red-500'}`}>
                                                        {member.adherence_rate || 0}%
                                                    </span>
                                                </div>
                                            </div>
                                        )}
                                    </div>
                                </div>

                                <button
                                    onClick={() => handleRemoveMember(member.id, member.name)}
                                    className={`p-2 rounded-lg transition-colors ${darkMode ? 'hover:bg-red-900/30 text-gray-500 hover:text-red-400' : 'hover:bg-red-50 text-gray-400 hover:text-red-500'}`}
                                >
                                    <AlertCircle className="w-5 h-5" />
                                </button>
                            </div>

                            {member.email_confirmed && (
                                <div className={`mt-4 pt-3 border-t flex justify-between items-center ${darkMode ? 'border-gray-700' : 'border-gray-100'}`}>
                                    <span className={`text-xs ${darkMode ? 'text-gray-500' : 'text-gray-400'}`}>View full health report</span>
                                    <ChevronRight className={`w-4 h-4 ${darkMode ? 'text-gray-500' : 'text-gray-300'}`} />
                                </div>
                            )}
                        </div>
                    ))}
                </div>
            )}
        </div>
    );
}
