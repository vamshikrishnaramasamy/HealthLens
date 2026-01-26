import { useState, useEffect } from 'react';
import { User, Mail, Shield, AlertCircle, Key, LogOut, Trash2, Plus, Phone, Users, RefreshCw } from 'lucide-react';
import { useAuth } from '../context/AuthContext';
import { useApp } from '../context/AppContext';
import { userApi, emergencyApi } from '../utils/api';

export default function ProfilePage() {
    const { user, logout } = useAuth();
    const { darkMode, showMessage } = useApp();
    const [profile, setProfile] = useState(null);
    const [contacts, setContacts] = useState([]);
    const [loading, setLoading] = useState(true);
    const [generatingCode, setGeneratingCode] = useState(false);

    // Edit Profile State
    const [isEditing, setIsEditing] = useState(false);
    const [editForm, setEditForm] = useState({ name: '', email: '' });

    // Add Contact State
    const [showAddContact, setShowAddContact] = useState(false);
    const [contactForm, setContactForm] = useState({ name: '', phone: '', relationship: '', email: '' });

    useEffect(() => {
        fetchData();
    }, []);

    async function fetchData() {
        setLoading(true);
        try {
            const [profileRes, contactsRes] = await Promise.all([
                userApi.getProfile(),
                emergencyApi.getContacts()
            ]);

            if (profileRes.ok) {
                const data = await profileRes.json();
                setProfile(data);
                setEditForm({ name: data.name, email: data.email });
            }
            if (contactsRes.ok) {
                const data = await contactsRes.json();
                setContacts(data.contacts || []);
            }
        } catch (err) {
            console.error('Error fetching profile:', err);
            showMessage('Failed to load profile data', 'error');
        } finally {
            setLoading(false);
        }
    }

    async function handleUpdateProfile() {
        try {
            const res = await userApi.updateProfile(editForm);
            if (res.ok) {
                const data = await res.json();
                setProfile({ ...profile, ...data.user });
                setIsEditing(false);
                showMessage('Profile updated successfully', 'success');
            } else {
                const err = await res.json();
                showMessage(err.error || 'Update failed', 'error');
            }
        } catch (err) {
            showMessage('Network error', 'error');
        }
    }

    async function handleGenerateCode() {
        setGeneratingCode(true);
        try {
            const res = await userApi.generateAccessCode();
            if (res.ok) {
                const data = await res.json();
                setProfile(prev => ({
                    ...prev,
                    access_code: data.access_code,
                    access_code_expires: data.expires
                }));
                showMessage('New access code generated', 'success');
            }
        } catch (err) {
            showMessage('Failed to generate code', 'error');
        } finally {
            setGeneratingCode(false);
        }
    }

    async function handleAddContact() {
        try {
            const res = await emergencyApi.addContact(contactForm);
            if (res.ok) {
                const data = await res.json();
                setContacts([...contacts, data.contact]);
                setShowAddContact(false);
                setContactForm({ name: '', phone: '', relationship: '', email: '' });
                showMessage('Emergency contact added', 'success');
            } else {
                const err = await res.json();
                showMessage(err.error || 'Failed to add contact', 'error');
            }
        } catch (err) {
            showMessage('Network error', 'error');
        }
    }

    async function handleDeleteContact(id) {
        if (!confirm('Are you sure you want to remove this contact?')) return;
        try {
            const res = await emergencyApi.deleteContact(id);
            if (res.ok) {
                setContacts(contacts.filter(c => c.id !== id));
                showMessage('Contact removed', 'success');
            }
        } catch (err) {
            showMessage('Failed to remove contact', 'error');
        }
    }

    if (loading) {
        return (
            <div className="flex justify-center items-center h-64">
                <div className="animate-spin w-8 h-8 border-4 border-purple-500 border-t-transparent rounded-full" />
            </div>
        );
    }

    return (
        <div className="pb-24 animate-fade-in space-y-6">
            {/* Header */}
            <div className="flex items-center justify-between">
                <h1 className={`text-2xl font-bold ${darkMode ? 'text-gray-100' : 'text-gray-900'}`}>Profile</h1>
                <button
                    onClick={logout}
                    className="p-2 text-red-500 hover:bg-red-50 dark:hover:bg-red-900/20 rounded-full transition-colors"
                    title="Logout"
                >
                    <LogOut className="w-6 h-6" />
                </button>
            </div>

            {/* Profile Card */}
            <div className={`card ${darkMode ? 'bg-gray-800' : 'bg-white'}`}>
                <div className="flex items-center gap-4 mb-6">
                    <div className="w-16 h-16 rounded-full bg-gradient-to-br from-teal-500 to-cyan-500 flex items-center justify-center text-2xl font-bold text-white shadow-lg">
                        {profile?.name?.charAt(0).toUpperCase()}
                    </div>
                    <div className="flex-1">
                        {isEditing ? (
                            <div className="space-y-3">
                                <input
                                    type="text"
                                    value={editForm.name}
                                    onChange={e => setEditForm({ ...editForm, name: e.target.value })}
                                    className="input p-2 rounded-lg border w-full"
                                    placeholder="Name"
                                />
                                <input
                                    type="email"
                                    value={editForm.email}
                                    onChange={e => setEditForm({ ...editForm, email: e.target.value })}
                                    className="input p-2 rounded-lg border w-full"
                                    placeholder="Email"
                                />
                                <div className="flex gap-2">
                                    <button onClick={handleUpdateProfile} className="px-3 py-1 bg-teal-500 text-white rounded-lg text-sm">Save</button>
                                    <button onClick={() => setIsEditing(false)} className="px-3 py-1 bg-slate-500 text-white rounded-lg text-sm">Cancel</button>
                                </div>
                            </div>
                        ) : (
                            <>
                                <h2 className={`text-xl font-bold ${darkMode ? 'text-slate-100' : 'text-slate-900'}`}>{profile?.name}</h2>
                                <p className={`text-sm ${darkMode ? 'text-slate-400' : 'text-slate-500'}`}>{profile?.email}</p>
                                <button
                                    onClick={() => setIsEditing(true)}
                                    className="text-teal-500 text-xs font-medium mt-1 hover:underline"
                                >
                                    Edit Profile
                                </button>
                            </>
                        )}
                    </div>
                </div>

                {/* Family Access Code */}
                <div className={`p-4 rounded-2xl border ${darkMode ? 'border-slate-700 bg-slate-700/30' : 'border-teal-100 bg-teal-50'}`}>
                    <div className="flex items-center gap-2 mb-2">
                        <Users className="w-5 h-5 text-teal-600 dark:text-teal-400" />
                        <h3 className={`font-semibold ${darkMode ? 'text-slate-200' : 'text-slate-800'}`}>Family Access Code</h3>
                    </div>
                    <p className={`text-xs mb-4 ${darkMode ? 'text-slate-400' : 'text-slate-600'}`}>
                        Share this code with family members so they can add you to their network.
                    </p>

                    <div className="flex items-center gap-3">
                        {profile?.access_code ? (
                            <div className={`flex-1 text-center py-3 text-2xl font-mono font-bold tracking-widest rounded-xl border-dashed border-2 ${darkMode ? 'border-teal-500/50 bg-slate-800 text-teal-400' : 'border-teal-300 bg-white text-teal-700'}`}>
                                {profile.access_code}
                            </div>
                        ) : (
                            <div className={`flex-1 text-center py-3 text-sm italic ${darkMode ? 'text-slate-500' : 'text-slate-400'}`}>
                                No active code
                            </div>
                        )}
                        <button
                            onClick={handleGenerateCode}
                            disabled={generatingCode}
                            className="p-3 bg-teal-600 text-white rounded-xl hover:bg-teal-700 transition-colors disabled:opacity-50 shadow-sm"
                        >
                            <RefreshCw className={`w-6 h-6 ${generatingCode ? 'animate-spin' : ''}`} />
                        </button>
                    </div>
                    {profile?.access_code_expires && (
                        <p className={`text-xs mt-2 text-center ${darkMode ? 'text-gray-500' : 'text-gray-500'}`}>
                            Expires: {new Date(profile.access_code_expires).toLocaleString()}
                        </p>
                    )}
                </div>
            </div>

            {/* Emergency Contacts */}
            <div className={`card ${darkMode ? 'bg-gray-800' : 'bg-white'}`}>
                <div className="flex items-center justify-between mb-4">
                    <div className="flex items-center gap-2">
                        <AlertCircle className="w-5 h-5 text-red-500" />
                        <h3 className={`font-bold ${darkMode ? 'text-gray-100' : 'text-gray-900'}`}>Emergency Contacts</h3>
                    </div>
                    <button
                        onClick={() => setShowAddContact(!showAddContact)}
                        className={`text-sm font-medium ${showAddContact ? 'text-red-500' : 'text-purple-500'}`}
                    >
                        {showAddContact ? 'Cancel' : '+ Add Contact'}
                    </button>
                </div>

                {showAddContact && (
                    <div className="mb-6 space-y-3 animate-fade-in">
                        <input
                            placeholder="Name"
                            value={contactForm.name}
                            onChange={e => setContactForm({ ...contactForm, name: e.target.value })}
                            className="input"
                        />
                        <div className="grid grid-cols-2 gap-3">
                            <input
                                placeholder="Phone"
                                value={contactForm.phone}
                                onChange={e => setContactForm({ ...contactForm, phone: e.target.value })}
                                className="input"
                            />
                            <input
                                placeholder="Relationship"
                                value={contactForm.relationship}
                                onChange={e => setContactForm({ ...contactForm, relationship: e.target.value })}
                                className="input"
                            />
                        </div>
                        <input
                            placeholder="Email (Optional)"
                            value={contactForm.email}
                            onChange={e => setContactForm({ ...contactForm, email: e.target.value })}
                            className="input"
                        />
                        <button onClick={handleAddContact} className="btn-primary w-full py-2 text-sm">
                            Save Contact
                        </button>
                    </div>
                )}

                <div className="space-y-3">
                    {contacts.length === 0 ? (
                        <p className={`text-center py-4 text-sm ${darkMode ? 'text-gray-500' : 'text-gray-400'}`}>
                            No emergency contacts added yet.
                        </p>
                    ) : (
                        contacts.map(contact => (
                            <div key={contact.id} className={`flex items-center justify-between p-3 rounded-xl border ${darkMode ? 'border-gray-700 bg-gray-700/30' : 'border-gray-100 bg-gray-50'}`}>
                                <div>
                                    <h4 className={`font-medium ${darkMode ? 'text-gray-200' : 'text-gray-800'}`}>{contact.name}</h4>
                                    <div className={`flex flex-wrap gap-x-3 text-xs ${darkMode ? 'text-gray-400' : 'text-gray-500'}`}>
                                        <span className="flex items-center gap-1"><Phone className="w-3 h-3" /> {contact.phone || 'No phone'}</span>
                                        <span>•</span>
                                        <span>{contact.relationship || 'Contact'}</span>
                                    </div>
                                </div>
                                <button
                                    onClick={() => handleDeleteContact(contact.id)}
                                    className="p-2 text-gray-400 hover:text-red-500 transition-colors"
                                >
                                    <Trash2 className="w-4 h-4" />
                                </button>
                            </div>
                        ))
                    )}
                </div>
            </div>

            {/* Account Actions */}
            <div className={`card ${darkMode ? 'bg-gray-800' : 'bg-white'}`}>
                <h3 className={`font-bold mb-4 ${darkMode ? 'text-gray-100' : 'text-gray-900'}`}>Account Settings</h3>
                <div className="space-y-2">
                    <button className={`w-full text-left p-3 rounded-xl flex items-center gap-3 transition-colors ${darkMode ? 'hover:bg-gray-700' : 'hover:bg-gray-50'}`}>
                        <Key className="w-5 h-5 text-gray-400" />
                        <span className={darkMode ? 'text-gray-300' : 'text-gray-700'}>Change Password</span>
                    </button>
                    <button className={`w-full text-left p-3 rounded-xl flex items-center gap-3 transition-colors text-red-500 hover:bg-red-50 dark:hover:bg-red-900/10`}>
                        <Trash2 className="w-5 h-5" />
                        <span>Delete Account</span>
                    </button>
                </div>
            </div>

            <div className="text-center text-xs text-gray-400 pt-4">
                Health Lens v1.0 • Built with ❤️
            </div>
        </div>
    );
}
