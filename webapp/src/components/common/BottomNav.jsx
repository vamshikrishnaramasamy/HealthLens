import { Home, Camera, Users, User, Sun, Moon } from 'lucide-react';
import { useApp } from '../../context/AppContext';
import { useAuth } from '../../context/AuthContext';

export default function BottomNav() {
    const { activeTab, setActiveTab, darkMode, toggleDarkMode } = useApp();
    const { user } = useAuth();

    const tabs = [
        { id: 'home', label: 'Home', icon: Home },
        { id: 'scanner', label: 'Scan', icon: Camera },
        {
            id: 'nutrition', label: 'Nutrition', icon: () => (
                <svg className="w-6 h-6" viewBox="0 0 24 24" fill="none" stroke="currentColor" strokeWidth="2">
                    <path d="M12 20.94c1.5 0 2.75 1.06 4 1.06 3 0 6-8 6-12.22A4.91 4.91 0 0 0 17 5c-2.22 0-4 1.44-5 2-1-.56-2.78-2-5-2a4.9 4.9 0 0 0-5 4.78C2 14 5 22 8 22c1.25 0 2.5-1.06 4-1.06Z" />
                    <path d="M10 2c1 .5 2 2 2 5" />
                </svg>
            )
        },
        { id: 'family', label: 'Family', icon: Users },
        { id: 'profile', label: 'Profile', icon: User },
    ];

    return (
        <nav className={`fixed bottom-0 left-0 right-0 z-50 ${darkMode ? 'bg-gray-900/95' : 'bg-white/95'} backdrop-blur-lg border-t ${darkMode ? 'border-gray-700' : 'border-gray-200'}`}>
            <div className="max-w-lg mx-auto px-4">
                <div className="flex justify-around items-center py-2">
                    {tabs.map((tab) => {
                        const Icon = tab.icon;
                        const isActive = activeTab === tab.id;

                        return (
                            <button
                                key={tab.id}
                                onClick={() => setActiveTab(tab.id)}
                                className={`flex flex-col items-center py-2 px-3 rounded-xl transition-all duration-200 ${isActive
                                        ? 'text-purple-600 dark:text-purple-400 scale-110'
                                        : 'text-gray-500 dark:text-gray-400 hover:text-gray-700 dark:hover:text-gray-300'
                                    }`}
                            >
                                <Icon className={`w-6 h-6 ${isActive ? 'drop-shadow-lg' : ''}`} />
                                <span className={`text-xs mt-1 font-medium ${isActive ? 'font-bold' : ''}`}>{tab.label}</span>
                            </button>
                        );
                    })}

                    {/* Dark mode toggle */}
                    <button
                        onClick={toggleDarkMode}
                        className="flex flex-col items-center py-2 px-3 text-gray-500 dark:text-gray-400 hover:text-gray-700 dark:hover:text-gray-300 transition-all"
                    >
                        {darkMode ? <Sun className="w-6 h-6" /> : <Moon className="w-6 h-6" />}
                        <span className="text-xs mt-1 font-medium">{darkMode ? 'Light' : 'Dark'}</span>
                    </button>
                </div>
            </div>
        </nav>
    );
}
