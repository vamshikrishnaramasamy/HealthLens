import { createContext, useContext, useState, useEffect } from 'react';

const AuthContext = createContext(null);

export function AuthProvider({ children }) {
    const [token, setToken] = useState(null);
    const [user, setUser] = useState(null);
    const [loading, setLoading] = useState(true);

    useEffect(() => {
        const savedToken = localStorage.getItem('healthlens_token');
        if (savedToken) {
            validateToken(savedToken);
        } else {
            setLoading(false);
        }
    }, []);

    async function validateToken(savedToken) {
        try {
            const res = await fetch('/api/auth/profile', {
                headers: { Authorization: `Bearer ${savedToken}` }
            });

            if (res.ok) {
                const userData = await res.json();
                setToken(savedToken);
                setUser(userData);
            } else {
                localStorage.removeItem('healthlens_token');
            }
        } catch (error) {
            console.error('Token validation error:', error);
        } finally {
            setLoading(false);
        }
    }

    async function login(email, password) {
        const res = await fetch('/api/auth/login', {
            method: 'POST',
            headers: { 'Content-Type': 'application/json' },
            body: JSON.stringify({ email, password })
        });

        const data = await res.json();
        if (res.ok) {
            setToken(data.token);
            setUser(data.user);
            localStorage.setItem('healthlens_token', data.token);
            return { success: true };
        }
        return { success: false, error: data.error || 'Login failed' };
    }

    async function register(name, email, password) {
        const res = await fetch('/api/auth/register', {
            method: 'POST',
            headers: { 'Content-Type': 'application/json' },
            body: JSON.stringify({ name, email, password })
        });

        const data = await res.json();
        if (res.ok) {
            setToken(data.token);
            setUser(data.user);
            localStorage.setItem('healthlens_token', data.token);
            return { success: true };
        }
        return { success: false, error: data.error || 'Registration failed' };
    }

    function logout() {
        setToken(null);
        setUser(null);
        localStorage.removeItem('healthlens_token');
    }

    return (
        <AuthContext.Provider value={{ token, user, loading, login, register, logout, setUser }}>
            {children}
        </AuthContext.Provider>
    );
}

export function useAuth() {
    const context = useContext(AuthContext);
    if (!context) {
        throw new Error('useAuth must be used within AuthProvider');
    }
    return context;
}
