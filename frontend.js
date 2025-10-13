import React, { useState, useEffect } from 'react';
import { Camera, Bell, Shield, Calendar, Users, TrendingUp, Pill, Clock, AlertCircle, CheckCircle, Sparkles } from 'lucide-react';

const MediTrackApp = () => {
  const [activeTab, setActiveTab] = useState('home');
  const [scanning, setScanning] = useState(false);
  const [scanProgress, setScanProgress] = useState(0);
  const [notifications, setNotifications] = useState(3);

  useEffect(() => {
    if (scanning) {
      const interval = setInterval(() => {
        setScanProgress(prev => {
          if (prev >= 100) {
            clearInterval(interval);
            setTimeout(() => {
              setScanning(false);
              setScanProgress(0);
              setActiveTab('results');
            }, 500);
            return 100;
          }
          return prev + 2;
        });
      }, 30);
      return () => clearInterval(interval);
    }
  }, [scanning]);

  const medications = [
    { name: 'Lisinopril', dosage: '10mg', time: '8:00 AM', taken: true, color: 'from-blue-500 to-cyan-500' },
    { name: 'Metformin', dosage: '500mg', time: '12:00 PM', taken: true, color: 'from-purple-500 to-pink-500' },
    { name: 'Atorvastatin', dosage: '20mg', time: '8:00 PM', taken: false, color: 'from-orange-500 to-red-500' },
  ];

  const stats = [
    { label: 'Adherence Rate', value: '94%', icon: TrendingUp, color: 'from-green-400 to-emerald-600' },
    { label: 'Days Streak', value: '23', icon: Calendar, color: 'from-blue-400 to-indigo-600' },
    { label: 'Medications', value: '5', icon: Pill, color: 'from-purple-400 to-pink-600' },
  ];

  const renderHome = () => (
    <div className="space-y-6 animate-fadeIn">
      {/* Hero Section */}
      <div className="relative overflow-hidden rounded-3xl bg-gradient-to-br from-indigo-600 via-purple-600 to-pink-500 p-8 text-white shadow-2xl">
        <div className="absolute top-0 right-0 w-64 h-64 bg-white opacity-10 rounded-full -mr-32 -mt-32 blur-3xl"></div>
        <div className="absolute bottom-0 left-0 w-48 h-48 bg-white opacity-10 rounded-full -ml-24 -mb-24 blur-3xl"></div>
        <div className="relative z-10">
          <div className="flex items-center gap-2 mb-4">
            <Sparkles className="w-6 h-6 animate-pulse" />
            <span className="text-sm font-semibold uppercase tracking-wider opacity-90">Your Health Dashboard</span>
          </div>
          <h2 className="text-3xl font-bold mb-2">Good Evening, Sarah</h2>
          <p className="text-lg opacity-90">You have 1 medication due in 30 minutes</p>
        </div>
      </div>

      {/* Stats Grid */}
      <div className="grid grid-cols-3 gap-4">
        {stats.map((stat, i) => (
          <div key={i} className="relative group">
            <div className="absolute inset-0 bg-gradient-to-br opacity-0 group-hover:opacity-100 transition-opacity duration-500 rounded-2xl blur-xl from-purple-400 to-pink-400"></div>
            <div className="relative bg-white rounded-2xl p-5 shadow-lg hover:shadow-2xl transition-all duration-300 hover:-translate-y-1">
              <div className={`w-12 h-12 rounded-xl bg-gradient-to-br ${stat.color} flex items-center justify-center mb-3 shadow-lg`}>
                <stat.icon className="w-6 h-6 text-white" />
              </div>
              <div className="text-2xl font-bold text-gray-900">{stat.value}</div>
              <div className="text-sm text-gray-500">{stat.label}</div>
            </div>
          </div>
        ))}
      </div>

      {/* Today's Medications */}
      <div className="bg-white rounded-3xl p-6 shadow-xl">
        <div className="flex items-center justify-between mb-6">
          <h3 className="text-xl font-bold text-gray-900">Today's Schedule</h3>
          <Clock className="w-5 h-5 text-gray-400" />
        </div>
        <div className="space-y-4">
          {medications.map((med, i) => (
            <div key={i} className="group relative">
              <div className={`absolute inset-0 bg-gradient-to-r ${med.color} opacity-0 group-hover:opacity-10 transition-opacity rounded-2xl`}></div>
              <div className="relative flex items-center gap-4 p-4 bg-gray-50 rounded-2xl hover:bg-gray-100 transition-all duration-300">
                <div className={`w-14 h-14 rounded-xl bg-gradient-to-br ${med.color} flex items-center justify-center shadow-lg`}>
                  <Pill className="w-7 h-7 text-white" />
                </div>
                <div className="flex-1">
                  <div className="font-semibold text-gray-900 text-lg">{med.name}</div>
                  <div className="text-sm text-gray-500">{med.dosage} • {med.time}</div>
                </div>
                {med.taken ? (
                  <div className="w-10 h-10 rounded-full bg-green-100 flex items-center justify-center">
                    <CheckCircle className="w-6 h-6 text-green-600" />
                  </div>
                ) : (
                  <div className="w-10 h-10 rounded-full bg-orange-100 flex items-center justify-center animate-pulse">
                    <Clock className="w-6 h-6 text-orange-600" />
                  </div>
                )}
              </div>
            </div>
          ))}
        </div>
      </div>
    </div>
  );

  const renderScanner = () => (
    <div className="space-y-6 animate-fadeIn">
      <div className="text-center mb-8">
        <h2 className="text-3xl font-bold text-gray-900 mb-2">AI Pill Scanner</h2>
        <p className="text-gray-600">Identify medications and check for interactions</p>
      </div>

      {!scanning && scanProgress === 0 && (
        <div className="relative">
          <div className="absolute inset-0 bg-gradient-to-br from-purple-500 to-pink-500 opacity-20 rounded-3xl blur-3xl"></div>
          <div className="relative bg-gradient-to-br from-gray-900 to-gray-800 rounded-3xl p-12 text-center shadow-2xl">
            <div className="w-32 h-32 mx-auto mb-6 rounded-full bg-gradient-to-br from-purple-500 to-pink-500 flex items-center justify-center shadow-2xl hover:scale-110 transition-transform duration-300">
              <Camera className="w-16 h-16 text-white" />
            </div>
            <h3 className="text-2xl font-bold text-white mb-4">Ready to Scan</h3>
            <p className="text-gray-300 mb-8">Take a photo of your medication for instant identification</p>
            <button
              onClick={() => setScanning(true)}
              className="px-8 py-4 bg-gradient-to-r from-purple-500 to-pink-500 text-white rounded-full font-semibold text-lg shadow-xl hover:shadow-2xl hover:scale-105 transition-all duration-300"
            >
              Start Scanning
            </button>
          </div>
        </div>
      )}

      {scanning && (
        <div className="relative">
          <div className="bg-gradient-to-br from-purple-50 to-pink-50 rounded-3xl p-12 text-center shadow-xl">
            <div className="relative w-32 h-32 mx-auto mb-6">
              <div className="absolute inset-0 rounded-full bg-gradient-to-br from-purple-500 to-pink-500 animate-pulse"></div>
              <div className="absolute inset-2 rounded-full bg-white flex items-center justify-center">
                <Camera className="w-12 h-12 text-purple-600 animate-bounce" />
              </div>
            </div>
            <h3 className="text-2xl font-bold text-gray-900 mb-4">Analyzing Image...</h3>
            <div className="max-w-md mx-auto">
              <div className="h-3 bg-gray-200 rounded-full overflow-hidden">
                <div
                  className="h-full bg-gradient-to-r from-purple-500 to-pink-500 transition-all duration-300 rounded-full"
                  style={{ width: `${scanProgress}%` }}
                ></div>
              </div>
              <p className="text-gray-600 mt-4">{scanProgress}% Complete</p>
            </div>
          </div>
        </div>
      )}
    </div>
  );

  const renderResults = () => (
    <div className="space-y-6 animate-fadeIn">
      <div className="bg-gradient-to-br from-green-500 to-emerald-600 rounded-3xl p-8 text-white shadow-2xl">
        <div className="flex items-center gap-4 mb-4">
          <div className="w-16 h-16 rounded-full bg-white bg-opacity-20 flex items-center justify-center">
            <CheckCircle className="w-10 h-10" />
          </div>
          <div>
            <h2 className="text-3xl font-bold">Medication Identified</h2>
            <p className="text-green-100">Analysis complete</p>
          </div>
        </div>
      </div>

      <div className="bg-white rounded-3xl p-6 shadow-xl">
        <h3 className="text-xl font-bold text-gray-900 mb-6">Identification Results</h3>
        <div className="space-y-4">
          <div className="flex gap-4 p-4 bg-gradient-to-br from-blue-50 to-indigo-50 rounded-2xl">
            <div className="w-16 h-16 rounded-xl bg-gradient-to-br from-blue-500 to-indigo-500 flex items-center justify-center shadow-lg flex-shrink-0">
              <Pill className="w-8 h-8 text-white" />
            </div>
            <div>
              <div className="font-bold text-gray-900 text-lg mb-1">Lisinopril 10mg</div>
              <div className="text-sm text-gray-600 mb-2">ACE Inhibitor - Blood Pressure</div>
              <div className="text-xs text-gray-500">White oval tablet with "LUPI" imprint</div>
            </div>
          </div>
        </div>
      </div>

      <div className="bg-white rounded-3xl p-6 shadow-xl">
        <div className="flex items-center gap-3 mb-4">
          <Shield className="w-6 h-6 text-green-600" />
          <h3 className="text-xl font-bold text-gray-900">Interaction Check</h3>
        </div>
        <div className="p-4 bg-green-50 border-2 border-green-200 rounded-2xl">
          <div className="flex items-center gap-3">
            <CheckCircle className="w-6 h-6 text-green-600" />
            <div>
              <div className="font-semibold text-green-900">No Interactions Detected</div>
              <div className="text-sm text-green-700">Safe to take with your current medications</div>
            </div>
          </div>
        </div>
      </div>

      <button
        onClick={() => setActiveTab('home')}
        className="w-full px-6 py-4 bg-gradient-to-r from-purple-500 to-pink-500 text-white rounded-full font-semibold shadow-lg hover:shadow-xl hover:scale-105 transition-all duration-300"
      >
        Add to My Medications
      </button>
    </div>
  );

  return (
    <div className="min-h-screen bg-gradient-to-br from-gray-50 via-purple-50 to-pink-50">
      {/* Header */}
      <div className="bg-white shadow-lg sticky top-0 z-50 border-b border-gray-100">
        <div className="max-w-4xl mx-auto px-6 py-4">
          <div className="flex items-center justify-between">
            <div className="flex items-center gap-3">
              <div className="w-10 h-10 rounded-xl bg-gradient-to-br from-purple-500 to-pink-500 flex items-center justify-center shadow-lg">
                <Pill className="w-6 h-6 text-white" />
              </div>
              <div>
                <h1 className="text-2xl font-bold bg-gradient-to-r from-purple-600 to-pink-600 bg-clip-text text-transparent">MediTrack</h1>
                <p className="text-xs text-gray-500">AI-Powered Health Management</p>
              </div>
            </div>
            <div className="relative">
              <Bell className="w-6 h-6 text-gray-600 cursor-pointer hover:text-purple-600 transition-colors" />
              {notifications > 0 && (
                <div className="absolute -top-1 -right-1 w-5 h-5 bg-gradient-to-br from-red-500 to-pink-500 rounded-full flex items-center justify-center text-white text-xs font-bold shadow-lg animate-pulse">
                  {notifications}
                </div>
              )}
            </div>
          </div>
        </div>
      </div>

      {/* Main Content */}
      <div className="max-w-4xl mx-auto px-6 py-8">
        {activeTab === 'home' && renderHome()}
        {activeTab === 'scanner' && renderScanner()}
        {activeTab === 'results' && renderResults()}
      </div>

      {/* Bottom Navigation */}
      <div className="fixed bottom-0 left-0 right-0 bg-white border-t border-gray-200 shadow-2xl">
        <div className="max-w-4xl mx-auto px-6 py-4">
          <div className="flex justify-around">
            {[
              { icon: Calendar, label: 'Home', id: 'home' },
              { icon: Camera, label: 'Scan', id: 'scanner' },
              { icon: Users, label: 'Family', id: 'family' },
            ].map((item) => (
              <button
                key={item.id}
                onClick={() => setActiveTab(item.id)}
                className={`flex flex-col items-center gap-1 px-6 py-2 rounded-xl transition-all duration-300 ${
                  activeTab === item.id
                    ? 'text-purple-600'
                    : 'text-gray-400 hover:text-gray-600'
                }`}
              >
                <item.icon className={`w-6 h-6 ${activeTab === item.id ? 'scale-110' : ''} transition-transform`} />
                <span className="text-xs font-semibold">{item.label}</span>
                {activeTab === item.id && (
                  <div className="w-1 h-1 bg-purple-600 rounded-full mt-1"></div>
                )}
              </button>
            ))}
          </div>
        </div>
      </div>

      <style jsx>{`
        @keyframes fadeIn {
          from {
            opacity: 0;
            transform: translateY(10px);
          }
          to {
            opacity: 1;
            transform: translateY(0);
          }
        }
        .animate-fadeIn {
          animation: fadeIn 0.5s ease-out;
        }
      `}</style>
    </div>
  );
};

window.MediTrackApp = MediTrackApp;