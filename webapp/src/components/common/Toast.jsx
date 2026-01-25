import { CheckCircle, AlertCircle, Info, X } from 'lucide-react';
import { useApp } from '../../context/AppContext';

export default function Toast() {
    const { message, messageType, setMessage, darkMode } = useApp();

    if (!message) return null;

    const icons = {
        success: CheckCircle,
        error: AlertCircle,
        info: Info,
        warning: AlertCircle,
    };

    const colors = {
        success: 'bg-green-500',
        error: 'bg-red-500',
        info: 'bg-blue-500',
        warning: 'bg-orange-500',
    };

    const Icon = icons[messageType] || Info;

    return (
        <div className="fixed top-4 left-1/2 transform -translate-x-1/2 z-50 animate-slide-up max-w-md w-full mx-4">
            <div className={`${colors[messageType]} text-white px-6 py-4 rounded-2xl shadow-2xl flex items-center gap-3`}>
                <Icon className="w-6 h-6 flex-shrink-0" />
                <span className="flex-1 font-medium">{message}</span>
                <button
                    onClick={() => setMessage(null)}
                    className="p-1 hover:bg-white/20 rounded-full transition-colors"
                >
                    <X className="w-5 h-5" />
                </button>
            </div>
        </div>
    );
}
