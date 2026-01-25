// API helper functions

export async function apiFetch(endpoint, options = {}) {
    const token = localStorage.getItem('healthlens_token');

    const config = {
        ...options,
        headers: {
            'Content-Type': 'application/json',
            ...(token && { Authorization: `Bearer ${token}` }),
            ...options.headers,
        },
    };

    const response = await fetch(`/api${endpoint}`, config);
    return response;
}

// Medications API
export const medicationsApi = {
    getAll: () => apiFetch('/medications'),
    create: (data) => apiFetch('/medications', { method: 'POST', body: JSON.stringify(data) }),
    update: (id, data) => apiFetch(`/medications/${id}`, { method: 'PUT', body: JSON.stringify(data) }),
    delete: (id) => apiFetch(`/medications/${id}`, { method: 'DELETE' }),
    getTakenToday: (date) => apiFetch(`/medications/taken-today?date=${date}`),
    getDosesToday: (date) => apiFetch(`/medications/doses-today?date=${date}`),
    takeDose: (medId, timeSlot, date) => apiFetch('/medications/take', {
        method: 'POST',
        body: JSON.stringify({ medication_id: medId, time_slot: timeSlot, date })
    }),
    undoTake: (medId, timeSlot, date) => apiFetch('/medications/undo-take', {
        method: 'POST',
        body: JSON.stringify({ medication_id: medId, time_slot: timeSlot, date })
    }),
};

// Scanner API
export const scannerApi = {
    scanPill: (image) => apiFetch('/scan/pill', { method: 'POST', body: JSON.stringify({ image }) }),
    scanPillByName: (pillName) => apiFetch('/scan/pill-by-name', { method: 'POST', body: JSON.stringify({ pill_name: pillName }) }),
    scanPrescription: (image) => apiFetch('/scan/prescription', { method: 'POST', body: JSON.stringify({ image }) }),
    scanFood: (image) => apiFetch('/scan/food', { method: 'POST', body: JSON.stringify({ image }) }),
};

// Food Tracking API
export const foodApi = {
    getHistory: (startDate, endDate) => apiFetch(`/nutrition/history?start=${startDate}&end=${endDate}`),
    saveEntry: (data) => apiFetch('/nutrition/entry', { method: 'POST', body: JSON.stringify(data) }),
    deleteEntry: (id) => apiFetch(`/nutrition/entry/${id}`, { method: 'DELETE' }),
    getDailySummary: (date) => apiFetch(`/nutrition/summary?date=${date}`),
    getRecommendations: (date, preferences = {}) => {
        const params = new URLSearchParams({ date });
        Object.entries(preferences).forEach(([key, val]) => {
            if (val) params.append(key, 'true');
        });
        return apiFetch(`/nutrition/recommendations?${params.toString()}`);
    },
};

// Stats API
export const statsApi = {
    getAdherence: () => apiFetch('/stats/adherence'),
};

// Auth & Profile API
export const userApi = {
    getProfile: () => apiFetch('/auth/profile'),
    updateProfile: (data) => apiFetch('/auth/update-profile', { method: 'PUT', body: JSON.stringify(data) }),
    generateAccessCode: () => apiFetch('/auth/generate-access-code', { method: 'POST' }),
    changePassword: (data) => apiFetch('/auth/change-password', { method: 'PUT', body: JSON.stringify(data) }),
    deleteAccount: () => apiFetch('/auth/delete-account', { method: 'DELETE' }),
};

// Family API
export const familyApi = {
    getMembers: () => apiFetch('/family/members'),
    addMember: (data) => apiFetch('/family/members', { method: 'POST', body: JSON.stringify(data) }),
    removeMember: (id) => apiFetch(`/family/members/${id}`, { method: 'DELETE' }),
    getReminders: () => apiFetch('/family/reminders/today'),
    getMemberDetails: (id) => apiFetch(`/family/members/${id}`),
};

// Emergency Contacts API
export const emergencyApi = {
    getContacts: () => apiFetch('/emergency/contacts'),
    addContact: (data) => apiFetch('/emergency/contacts', { method: 'POST', body: JSON.stringify(data) }),
    deleteContact: (id) => apiFetch(`/emergency/contacts/${id}`, { method: 'DELETE' }),
};
