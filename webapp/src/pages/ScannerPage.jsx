import { useState, useRef, useEffect } from 'react';
import { Camera, FileText, Pill, Sparkles, X, RefreshCw, Upload, CheckCircle } from 'lucide-react';
import { useApp } from '../context/AppContext';
import { scannerApi, medicationsApi } from '../utils/api';

export default function ScannerPage() {
    const { darkMode, showMessage } = useApp();
    const [mode, setMode] = useState('pill'); // 'pill' or 'prescription'
    const [previewUrl, setPreviewUrl] = useState(null);
    const [scanning, setScanning] = useState(false);
    const [progress, setProgress] = useState(0);
    const [result, setResult] = useState(null);
    const [pillName, setPillName] = useState('');
    const fileInputRef = useRef(null);

    // Handle paste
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

    async function scanPill() {
        if (!previewUrl) return;

        setScanning(true);
        setProgress(5);

        const interval = setInterval(() => {
            setProgress(p => Math.min(95, p + 8));
        }, 300);

        try {
            const res = await scannerApi.scanPill(previewUrl);
            clearInterval(interval);
            setProgress(100);

            const data = await res.json();

            setTimeout(() => {
                setScanning(false);
                setProgress(0);
                if (res.ok) {
                    setResult(data);
                } else {
                    showMessage(data.error || 'Scan failed', 'error');
                }
            }, 500);
        } catch (err) {
            clearInterval(interval);
            setScanning(false);
            setProgress(0);
            showMessage('Network error', 'error');
        }
    }

    async function searchByName() {
        if (!pillName.trim()) {
            showMessage('Please enter a pill name', 'error');
            return;
        }

        setScanning(true);
        setProgress(5);

        const interval = setInterval(() => {
            setProgress(p => Math.min(95, p + 10));
        }, 200);

        try {
            const res = await scannerApi.scanPillByName(pillName);
            clearInterval(interval);
            setProgress(100);

            const data = await res.json();

            setTimeout(() => {
                setScanning(false);
                setProgress(0);
                if (res.ok) {
                    setResult(data);
                } else {
                    showMessage(data.error || 'Search failed', 'error');
                }
            }, 500);
        } catch (err) {
            clearInterval(interval);
            setScanning(false);
            setProgress(0);
            showMessage('Network error', 'error');
        }
    }

    async function addToMedications() {
        if (!result?.pill) return;

        try {
            const res = await medicationsApi.create({
                name: result.pill.name,
                dosage: result.pill.dosage,
                frequency: 'daily',
                time_slots: JSON.stringify(['08:00']),
                instructions: result.pill.instructions || '',
                side_effects: result.pill.side_effects || ''
            });

            if (res.ok) {
                showMessage('✅ Medication added to your profile!', 'success');
                reset();
            } else {
                showMessage('Failed to add medication', 'error');
            }
        } catch (err) {
            showMessage('Error adding medication', 'error');
        }
    }

    function reset() {
        setPreviewUrl(null);
        setResult(null);
        setScanning(false);
        setProgress(0);
        setPillName('');
        if (fileInputRef.current) {
            fileInputRef.current.value = '';
        }
    }

    return (
        <div className="pb-24 animate-fade-in">
            {/* Header */}
            <div className="relative overflow-hidden rounded-3xl p-8 mb-8">
                <div className={`absolute inset-0 ${darkMode
                    ? 'bg-gradient-to-br from-purple-900/50 via-gray-900 to-gray-900'
                    : 'bg-gradient-to-br from-purple-100 via-white to-white'
                    }`} />
                <div className="absolute top-0 right-0 w-64 h-64 bg-purple-500/20 rounded-full blur-3xl -mr-32 -mt-32" />

                <div className="relative z-10 text-center">
                    <h1 className={`text-4xl font-extrabold mb-2 ${darkMode
                        ? 'text-transparent bg-clip-text bg-gradient-to-r from-purple-300 to-pink-300'
                        : 'text-transparent bg-clip-text bg-gradient-to-r from-purple-600 to-pink-600'
                        }`}>
                        AI Scanner
                    </h1>
                    <p className={`text-lg ${darkMode ? 'text-gray-400' : 'text-gray-600'}`}>
                        Scan pills or prescriptions with Gemini AI
                    </p>
                </div>
            </div>

            {/* Mode Toggle */}
            <div className="flex justify-center mb-8">
                <div className={`rounded-full p-1 flex gap-1 ${darkMode ? 'bg-gray-800' : 'bg-gray-100'}`}>
                    <button
                        onClick={() => { setMode('pill'); reset(); }}
                        className={`px-6 py-2 rounded-full font-semibold transition-all flex items-center gap-2 ${mode === 'pill'
                            ? 'bg-purple-500 text-white shadow-lg'
                            : darkMode ? 'text-gray-300' : 'text-gray-600'
                            }`}
                    >
                        <Pill className="w-4 h-4" />
                        Pill
                    </button>
                    <button
                        onClick={() => { setMode('prescription'); reset(); }}
                        className={`px-6 py-2 rounded-full font-semibold transition-all flex items-center gap-2 ${mode === 'prescription'
                            ? 'bg-purple-500 text-white shadow-lg'
                            : darkMode ? 'text-gray-300' : 'text-gray-600'
                            }`}
                    >
                        <FileText className="w-4 h-4" />
                        Prescription
                    </button>
                </div>
            </div>

            {/* Content */}
            {!previewUrl && !result && !scanning && (
                <div className={`card ${darkMode ? 'bg-gray-800' : 'bg-white'} text-center`}>
                    <div className="w-24 h-24 mx-auto mb-6 rounded-full bg-gradient-to-br from-purple-500 to-pink-500 flex items-center justify-center shadow-2xl">
                        <Camera className="w-12 h-12 text-white" />
                    </div>

                    <h3 className={`text-2xl font-bold mb-2 ${darkMode ? 'text-gray-100' : 'text-gray-900'}`}>
                        Ready to Scan
                    </h3>
                    <p className={`mb-6 ${darkMode ? 'text-gray-400' : 'text-gray-600'}`}>
                        {mode === 'pill' ? 'Identify any pill with AI' : 'Extract medications from prescriptions'}
                    </p>

                    <input
                        ref={fileInputRef}
                        type="file"
                        accept="image/*"
                        onChange={handleFileSelect}
                        className="hidden"
                    />

                    <div className="space-y-4 max-w-sm mx-auto">
                        <button
                            onClick={() => fileInputRef.current?.click()}
                            className="btn-primary w-full flex items-center justify-center gap-2"
                        >
                            <Upload className="w-5 h-5" />
                            Upload or Take Photo
                        </button>

                        {mode === 'pill' && (
                            <>
                                <div className={`text-sm ${darkMode ? 'text-gray-500' : 'text-gray-400'}`}>or</div>

                                <div className="flex gap-2">
                                    <input
                                        type="text"
                                        value={pillName}
                                        onChange={(e) => setPillName(e.target.value)}
                                        placeholder="Enter pill name..."
                                        className="input flex-1"
                                        onKeyDown={(e) => e.key === 'Enter' && searchByName()}
                                    />
                                    <button onClick={searchByName} className="btn-secondary">
                                        Search
                                    </button>
                                </div>
                            </>
                        )}
                    </div>

                    <p className={`text-xs mt-6 ${darkMode ? 'text-gray-500' : 'text-gray-400'}`}>
                        💡 Tip: Paste an image with <strong>Ctrl/Cmd+V</strong>
                    </p>
                </div>
            )}

            {/* Scanning Animation */}
            {scanning && (
                <div className={`card ${darkMode ? 'bg-gray-800' : 'bg-white'} text-center`}>
                    <div className="relative w-32 h-32 mx-auto mb-6">
                        <div className="absolute inset-0 rounded-full bg-gradient-to-br from-purple-500 to-pink-500 animate-pulse" />
                        <div className={`absolute inset-2 rounded-full flex items-center justify-center ${darkMode ? 'bg-gray-700' : 'bg-white'}`}>
                            <Sparkles className="w-12 h-12 text-purple-600 animate-pulse" />
                        </div>
                    </div>

                    <h3 className={`text-2xl font-bold mb-4 ${darkMode ? 'text-gray-100' : 'text-gray-900'}`}>
                        Analyzing with AI...
                    </h3>

                    <div className="max-w-md mx-auto">
                        <div className={`h-3 rounded-full overflow-hidden ${darkMode ? 'bg-gray-700' : 'bg-gray-200'}`}>
                            <div
                                className="h-full bg-gradient-to-r from-purple-500 to-pink-500 transition-all duration-300 rounded-full"
                                style={{ width: `${progress}%` }}
                            />
                        </div>
                        <p className={`mt-4 ${darkMode ? 'text-gray-300' : 'text-gray-600'}`}>
                            {progress}% Complete
                        </p>
                    </div>
                </div>
            )}

            {/* Preview */}
            {previewUrl && !result && !scanning && (
                <div className={`card ${darkMode ? 'bg-gray-800' : 'bg-white'}`}>
                    <h3 className={`text-xl font-bold mb-4 ${darkMode ? 'text-gray-100' : 'text-gray-900'}`}>
                        Preview
                    </h3>

                    <div className="flex flex-col sm:flex-row gap-6 items-center">
                        <img
                            src={previewUrl}
                            alt="Preview"
                            className={`w-full sm:w-48 h-48 object-contain rounded-xl border-2 ${darkMode ? 'border-gray-600' : 'border-gray-200'}`}
                        />

                        <div className="flex-1 text-center sm:text-left">
                            <p className={`mb-6 ${darkMode ? 'text-gray-300' : 'text-gray-600'}`}>
                                Ready to analyze with AI?
                            </p>

                            <div className="flex flex-col sm:flex-row gap-3">
                                <button onClick={scanPill} className="btn-primary flex items-center justify-center gap-2">
                                    <Sparkles className="w-5 h-5" />
                                    {mode === 'pill' ? 'Identify Pill' : 'Extract Medications'}
                                </button>
                                <button onClick={reset} className="btn-secondary flex items-center justify-center gap-2">
                                    <X className="w-5 h-5" />
                                    Cancel
                                </button>
                            </div>
                        </div>
                    </div>
                </div>
            )}

            {/* Results */}
            {result?.pill && (
                <div className="space-y-6">
                    <div className="bg-gradient-to-br from-green-500 to-emerald-600 rounded-3xl p-8 text-white shadow-2xl">
                        <div className="flex items-center gap-4">
                            <div className="w-16 h-16 rounded-full bg-white/20 flex items-center justify-center">
                                <CheckCircle className="w-10 h-10" />
                            </div>
                            <div>
                                <h2 className="text-3xl font-bold">Medication Identified</h2>
                                <p className="text-green-100">
                                    {Math.round((result.confidence || 0.85) * 100)}% confidence
                                </p>
                            </div>
                        </div>
                    </div>

                    <div className={`card ${darkMode ? 'bg-gray-800' : 'bg-white'}`}>
                        <div className={`flex gap-6 p-4 rounded-2xl ${darkMode ? 'bg-gray-700' : 'bg-gradient-to-br from-blue-50 to-indigo-50'}`}>
                            <div className="w-20 h-20 rounded-xl bg-gradient-to-br from-blue-500 to-indigo-500 flex items-center justify-center flex-shrink-0">
                                <Pill className="w-10 h-10 text-white" />
                            </div>
                            <div className="flex-1">
                                <h3 className={`text-2xl font-bold mb-1 ${darkMode ? 'text-gray-100' : 'text-gray-900'}`}>
                                    {result.pill.name}
                                </h3>
                                <p className={`text-lg mb-2 ${darkMode ? 'text-gray-300' : 'text-gray-700'}`}>
                                    {result.pill.dosage}
                                </p>
                                <p className={`text-sm ${darkMode ? 'text-gray-400' : 'text-gray-600'}`}>
                                    {result.pill.category} • {result.pill.description}
                                </p>
                            </div>
                        </div>

                        {result.pill.side_effects && (
                            <div className={`mt-4 p-4 rounded-xl ${darkMode ? 'bg-orange-900/30' : 'bg-orange-50'}`}>
                                <h4 className={`font-semibold mb-2 ${darkMode ? 'text-orange-300' : 'text-orange-800'}`}>
                                    Side Effects
                                </h4>
                                <p className={`text-sm ${darkMode ? 'text-orange-200' : 'text-orange-700'}`}>
                                    {result.pill.side_effects}
                                </p>
                            </div>
                        )}
                    </div>

                    <div className="flex flex-col sm:flex-row gap-3">
                        <button onClick={addToMedications} className="btn-primary flex-1 flex items-center justify-center gap-2">
                            <Sparkles className="w-5 h-5" />
                            Add to My Medications
                        </button>
                        <button onClick={reset} className="btn-secondary flex items-center justify-center gap-2">
                            <RefreshCw className="w-5 h-5" />
                            Scan Another
                        </button>
                    </div>
                </div>
            )}
        </div>
    );
}
