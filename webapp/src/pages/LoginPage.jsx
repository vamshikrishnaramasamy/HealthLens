import { useState } from 'react';
import { Eye, EyeOff, Sparkles } from 'lucide-react';
import { useAuth } from '../context/AuthContext';
import { useApp } from '../context/AppContext';

export default function LoginPage() {
    const { login, register } = useAuth();
    const { darkMode, showMessage } = useApp();
    const [isLogin, setIsLogin] = useState(true);
    const [showPassword, setShowPassword] = useState(false);
    const [loading, setLoading] = useState(false);

    const [form, setForm] = useState({
        name: '',
        email: '',
        password: ''
    });

    async function handleSubmit(e) {
        e.preventDefault();
        setLoading(true);

        const result = isLogin
            ? await login(form.email, form.password)
            : await register(form.name, form.email, form.password);

        setLoading(false);

        if (!result.success) {
            showMessage(result.error, 'error');
        }
    }

    return (
        <div className={`min-h-screen flex items-center justify-center p-4 transition-colors duration-300 ${darkMode ? 'bg-slate-900' : 'bg-slate-50'}`}>
            <div className="w-full max-w-md">
                {/* Logo */}
                <div className="text-center mb-10">
                    <div className="w-20 h-20 mx-auto mb-6 rounded-2xl bg-gradient-to-br from-teal-500 to-cyan-500 flex items-center justify-center shadow-lg shadow-teal-500/20">
                        <Sparkles className="w-10 h-10 text-white" />
                    </div>
                    <h1 className={`text-4xl font-bold tracking-tight mb-2 ${darkMode ? 'text-slate-100' : 'text-slate-900'}`}>
                        Health Lens
                    </h1>
                    <p className={`text-lg ${darkMode ? 'text-slate-400' : 'text-slate-500'}`}>
                        AI-powered health companion
                    </p>
                </div>

                {/* Form Card */}
                <div className={`card ${darkMode ? 'bg-slate-800 border-slate-700' : 'bg-white border-slate-100'}`}>
                    {/* Toggle */}
                    <div className="flex mb-8 border-b border-slate-100 dark:border-slate-700">
                        <button
                            onClick={() => setIsLogin(true)}
                            className={`flex-1 py-3 text-center font-medium transition-all relative ${isLogin
                                ? 'text-teal-600 dark:text-teal-400'
                                : darkMode ? 'text-slate-400 hover:text-slate-300' : 'text-slate-500 hover:text-slate-700'
                                }`}
                        >
                            Sign In
                            {isLogin && (
                                <div className="absolute bottom-0 left-0 w-full h-0.5 bg-teal-500 rounded-t-full" />
                            )}
                        </button>
                        <button
                            onClick={() => setIsLogin(false)}
                            className={`flex-1 py-3 text-center font-medium transition-all relative ${!isLogin
                                ? 'text-teal-600 dark:text-teal-400'
                                : darkMode ? 'text-slate-400 hover:text-slate-300' : 'text-slate-500 hover:text-slate-700'
                                }`}
                        >
                            Create Account
                            {!isLogin && (
                                <div className="absolute bottom-0 left-0 w-full h-0.5 bg-teal-500 rounded-t-full" />
                            )}
                        </button>
                    </div>

                    <form onSubmit={handleSubmit} className="space-y-5">
                        {!isLogin && (
                            <div>
                                <label className={`block text-sm font-medium mb-1.5 ${darkMode ? 'text-slate-300' : 'text-slate-700'}`}>
                                    Full Name
                                </label>
                                <input
                                    type="text"
                                    value={form.name}
                                    onChange={(e) => setForm({ ...form, name: e.target.value })}
                                    className="input"
                                    placeholder="Enter your name"
                                    required={!isLogin}
                                />
                            </div>
                        )}

                        <div>
                            <label className={`block text-sm font-medium mb-1.5 ${darkMode ? 'text-slate-300' : 'text-slate-700'}`}>
                                Email Address
                            </label>
                            <input
                                type="email"
                                value={form.email}
                                onChange={(e) => setForm({ ...form, email: e.target.value })}
                                className="input"
                                placeholder="name@example.com"
                                required
                            />
                        </div>

                        <div>
                            <label className={`block text-sm font-medium mb-1.5 ${darkMode ? 'text-slate-300' : 'text-slate-700'}`}>
                                Password
                            </label>
                            <div className="relative">
                                <input
                                    type={showPassword ? 'text' : 'password'}
                                    value={form.password}
                                    onChange={(e) => setForm({ ...form, password: e.target.value })}
                                    className="input pr-12"
                                    placeholder="Enter password"
                                    required
                                />
                                <button
                                    type="button"
                                    onClick={() => setShowPassword(!showPassword)}
                                    className={`absolute right-3 top-1/2 -translate-y-1/2 p-1 rounded-md hover:bg-slate-100 dark:hover:bg-slate-700 transition-colors ${darkMode ? 'text-slate-400' : 'text-slate-500'}`}
                                >
                                    {showPassword ? <EyeOff className="w-4 h-4" /> : <Eye className="w-4 h-4" />}
                                </button>
                            </div>
                        </div>

                        <div className="pt-2">
                            <button
                                type="submit"
                                disabled={loading}
                                className="btn-primary w-full flex items-center justify-center gap-2 shadow-lg shadow-teal-500/20"
                            >
                                {loading ? (
                                    <div className="w-5 h-5 border-2 border-white border-t-transparent rounded-full animate-spin" />
                                ) : (
                                    <>
                                        {isLogin ? 'Sign In to Dashboard' : 'Create Free Account'}
                                    </>
                                )}
                            </button>
                        </div>
                    </form>
                </div>

                <p className={`text-center text-sm mt-8 ${darkMode ? 'text-slate-500' : 'text-slate-400'}`}>
                    By continuing, you agree to our Terms of Service and Privacy Policy
                </p>
            </div>
        </div>
    );
}
