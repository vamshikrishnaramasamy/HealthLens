import { createContext, useContext, useState, useEffect } from 'react';

const AppContext = createContext(null);

export function AppProvider({ children }) {
    const [darkMode, setDarkMode] = useState(() => {
        const saved = localStorage.getItem('healthlens_darkMode');
        return saved ? JSON.parse(saved) : false;
    });

    const [activeTab, setActiveTab] = useState('home');
    const [message, setMessage] = useState(null);
    const [messageType, setMessageType] = useState('info');

    useEffect(() => {
        localStorage.setItem('healthlens_darkMode', JSON.stringify(darkMode));
        if (darkMode) {
            document.documentElement.classList.add('dark');
        } else {
            document.documentElement.classList.remove('dark');
        }
    }, [darkMode]);

    function showMessage(text, type = 'info', duration = 5000) {
        setMessage(text);
        setMessageType(type);
        if (duration) {
            setTimeout(() => setMessage(null), duration);
        }
    }

    function toggleDarkMode() {
        setDarkMode(prev => !prev);
    }

    return (
        <AppContext.Provider value={{
            darkMode,
            toggleDarkMode,
            activeTab,
            setActiveTab,
            message,
            messageType,
            showMessage,
            setMessage
        }}>
            {children}
        </AppContext.Provider>
    );
}

export function useApp() {
    const context = useContext(AppContext);
    if (!context) {
        throw new Error('useApp must be used within AppProvider');
    }
    return context;
}
