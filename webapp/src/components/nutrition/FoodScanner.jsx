import { useState, useRef, useEffect } from 'react';
import { Camera, Sparkles, X, RefreshCw, Upload } from 'lucide-react';
import { useApp } from '../../context/AppContext';
import { scannerApi, foodApi } from '../../utils/api';
import NutritionLabel from './NutritionLabel';

export default function FoodScanner() {
    const { darkMode, showMessage } = useApp();
    const [previewUrl, setPreviewUrl] = useState(null);
    const [scanning, setScanning] = useState(false);
    const [progress, setProgress] = useState(0);
    const [result, setResult] = useState(null);
    const fileInputRef = useRef(null);

    // Handle paste from clipboard
    useEffect(() => {
        function handlePaste(e) {
            const items = e.clipboardData?.items;
            if (!items) return;

            for (let i = 0; i < items.length; i++) {
                if (items[i].type.indexOf('image') !== -1) {
                    e.preventDefault();
                    const blob = items[i].getAsFile();
                    const reader = new FileReader();
                    reader.onload = () => {
                        setPreviewUrl(reader.result);
                        setResult(null);
                        showMessage('📋 Image pasted - ready to scan!', 'success');
                    };
                    reader.readAsDataURL(blob);
                    break;
                }
            }
        }

        document.addEventListener('paste', handlePaste);
        return () => document.removeEventListener('paste', handlePaste);
    }, []);

    function handleFileSelect(e) {
        const file = e.target.files[0];
        if (!file) return;

        const reader = new FileReader();
        reader.onload = () => {
            setPreviewUrl(reader.result);
            setResult(null);
        };
        reader.readAsDataURL(file);
    }

    async function analyzeFood() {
        if (!previewUrl) {
            showMessage('No image to analyze', 'error');
            return;
        }

        setScanning(true);
        setProgress(5);

        const interval = setInterval(() => {
            setProgress(p => Math.min(95, p + 6));
        }, 350);

        try {
            const res = await scannerApi.scanFood(previewUrl);
            clearInterval(interval);
            setProgress(100);

            const data = await res.json();

            setTimeout(() => {
                setScanning(false);
                setProgress(0);
                if (res.ok && data.food) {
                    setResult(data);
                } else {
                    showMessage(data.error || 'Analysis failed', 'error');
                }
            }, 500);
        } catch (err) {
            clearInterval(interval);
            setScanning(false);
            setProgress(0);
            showMessage('Network error during analysis', 'error');
        }
    }

    async function saveToHistory() {
        if (!result?.food) return;

        try {
            const res = await foodApi.saveEntry({
                food_name: result.food.food_name,
                serving_size: result.food.serving_size,
                calories: result.food.calories,
                macros: result.food.macros,
                vitamins_minerals: result.food.vitamins_minerals,
                health_score: result.food.health_score,
                date: new Date().toISOString().split('T')[0],
                time: new Date().toTimeString().split(' ')[0].substring(0, 5)
            });

            if (res.ok) {
                showMessage('✅ Saved to nutrition history!', 'success');
            } else {
                showMessage('Could not save to history', 'error');
            }
        } catch (err) {
            showMessage('Error saving to history', 'error');
        }
    }

    function reset() {
        setPreviewUrl(null);
        setResult(null);
        setScanning(false);
        setProgress(0);
        if (fileInputRef.current) {
            fileInputRef.current.value = '';
        }
    }

    // Start screen
    if (!previewUrl && !result) {
        return (
            <div className="animate-fade-in">
                <div className={`card ${darkMode ? 'bg-gray-800' : 'bg-white'} text-center`}>
                    <div className="w-24 h-24 mx-auto mb-6 rounded-full bg-gradient-to-br from-green-500 to-emerald-500 flex items-center justify-center shadow-2xl">
                        <Camera className="w-12 h-12 text-white" />
                    </div>

                    <h3 className={`text-2xl font-bold mb-2 ${darkMode ? 'text-gray-100' : 'text-gray-900'}`}>
                        Food Scanner
                    </h3>
                    <p className={`mb-6 ${darkMode ? 'text-gray-400' : 'text-gray-600'}`}>
                        Scan any food to get detailed nutrition information
                    </p>

                    <input
                        ref={fileInputRef}
                        type="file"
                        accept="image/*"
                        onChange={handleFileSelect}
                        className="hidden"
                    />

                    <div className="space-y-3 max-w-sm mx-auto">
                        <button
                            onClick={() => fileInputRef.current?.click()}
                            className="btn-success w-full flex items-center justify-center gap-2"
                        >
                            <Upload className="w-5 h-5" />
                            Upload or Take Photo
                        </button>
                    </div>

                    <p className={`text-xs mt-6 ${darkMode ? 'text-gray-500' : 'text-gray-400'}`}>
                        💡 Tip: You can also <strong>paste an image (Ctrl/Cmd+V)</strong> directly!
                    </p>
                </div>
            </div>
        );
    }

    // Scanning/analyzing screen
    if (scanning) {
        return (
            <div className={`card ${darkMode ? 'bg-gray-800' : 'bg-white'} text-center animate-fade-in`}>
                <div className="relative w-32 h-32 mx-auto mb-6">
                    <div className="absolute inset-0 rounded-full bg-gradient-to-br from-green-500 to-emerald-500 animate-pulse" />
                    <div className={`absolute inset-2 rounded-full flex items-center justify-center ${darkMode ? 'bg-gray-700' : 'bg-white'}`}>
                        <Sparkles className="w-12 h-12 text-green-600 animate-pulse" />
                    </div>
                </div>

                <h3 className={`text-2xl font-bold mb-4 ${darkMode ? 'text-gray-100' : 'text-gray-900'}`}>
                    Analyzing with AI...
                </h3>

                <div className="max-w-md mx-auto">
                    <div className={`h-3 rounded-full overflow-hidden ${darkMode ? 'bg-gray-700' : 'bg-gray-200'}`}>
                        <div
                            className="h-full bg-gradient-to-r from-green-500 to-emerald-500 transition-all duration-300 rounded-full"
                            style={{ width: `${progress}%` }}
                        />
                    </div>
                    <p className={`mt-4 ${darkMode ? 'text-gray-300' : 'text-gray-600'}`}>
                        {progress}% Complete
                    </p>
                    <p className={`text-sm mt-2 ${darkMode ? 'text-gray-500' : 'text-gray-400'}`}>
                        Using Gemini AI
                    </p>
                </div>
            </div>
        );
    }

    // Preview screen (before analysis)
    if (previewUrl && !result) {
        return (
            <div className={`card ${darkMode ? 'bg-gray-800' : 'bg-white'} animate-fade-in`}>
                <h3 className={`text-xl font-bold mb-4 ${darkMode ? 'text-gray-100' : 'text-gray-900'}`}>
                    Preview Image
                </h3>

                <div className="flex flex-col sm:flex-row gap-6 items-center">
                    <img
                        src={previewUrl}
                        alt="Food preview"
                        className={`w-full sm:w-48 h-48 object-contain rounded-xl border-2 ${darkMode ? 'border-gray-600' : 'border-gray-200'}`}
                    />

                    <div className="flex-1 text-center sm:text-left">
                        <p className={`mb-6 ${darkMode ? 'text-gray-300' : 'text-gray-600'}`}>
                            Ready to analyze this food with AI?
                        </p>

                        <div className="flex flex-col sm:flex-row gap-3">
                            <button onClick={analyzeFood} className="btn-success flex items-center justify-center gap-2">
                                <Sparkles className="w-5 h-5" />
                                Analyze Nutrition
                            </button>
                            <button onClick={reset} className="btn-secondary flex items-center justify-center gap-2">
                                <X className="w-5 h-5" />
                                Cancel
                            </button>
                        </div>
                    </div>
                </div>
            </div>
        );
    }

    // Results screen
    if (result?.food) {
        return (
            <div className="space-y-6 animate-fade-in">
                <NutritionLabel food={result.food} confidence={result.confidence} />

                <div className="flex flex-col sm:flex-row gap-3">
                    <button onClick={saveToHistory} className="btn-success flex-1 flex items-center justify-center gap-2">
                        <Sparkles className="w-5 h-5" />
                        Save to History
                    </button>
                    <button onClick={reset} className="btn-secondary flex items-center justify-center gap-2">
                        <RefreshCw className="w-5 h-5" />
                        Scan Another
                    </button>
                </div>
            </div>
        );
    }

    return null;
}
