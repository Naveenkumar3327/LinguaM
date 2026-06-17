import React, { useState, useEffect } from 'react';
import LandingPage from './pages/LandingPage';
import AuthPages from './pages/AuthPages';
import TranslatorView from './pages/TranslatorView';
import UserDashboard from './pages/UserDashboard';
import AdminDashboard from './pages/AdminDashboard';
import { Sparkles, Languages, LogOut, Sun, Moon, LayoutDashboard, User as UserIcon } from 'lucide-react';

export interface User {
  id: number;
  name: string;
  email: string;
  role: string;
  created_at: string;
}

export interface Toast {
  message: string;
  type: 'success' | 'error' | 'info';
  id: string;
}

function App() {
  const [currentTab, setCurrentTab] = useState<string>('landing');
  const [theme, setTheme] = useState<'dark' | 'light'>('dark');
  const [user, setUser] = useState<User | null>(null);
  const [token, setToken] = useState<string | null>(null);
  const [toasts, setToasts] = useState<Toast[]>([]);

  // Load auth state from local storage on mount
  useEffect(() => {
    const savedToken = localStorage.getItem('linguam_token');
    const savedUser = localStorage.getItem('linguam_user');
    if (savedToken && savedUser) {
      setToken(savedToken);
      setUser(JSON.parse(savedUser));
      // Auto route to translator dashboard if logged in
      setCurrentTab('translate');
    }
  }, []);

  // Sync theme with HTML tag
  useEffect(() => {
    const root = window.document.documentElement;
    if (theme === 'dark') {
      root.classList.remove('light');
    } else {
      root.classList.add('light');
    }
  }, [theme]);

  const toggleTheme = () => {
    setTheme(prev => prev === 'dark' ? 'light' : 'dark');
  };

  const handleLogin = (newToken: string, newUser: User) => {
    setToken(newToken);
    setUser(newUser);
    localStorage.setItem('linguam_token', newToken);
    localStorage.setItem('linguam_user', JSON.stringify(newUser));
    showToast(`Welcome back, ${newUser.name}!`, 'success');
    setCurrentTab('translate');
  };

  const handleLogout = () => {
    setToken(null);
    setUser(null);
    localStorage.removeItem('linguam_token');
    localStorage.removeItem('linguam_user');
    showToast('Logged out successfully', 'info');
    setCurrentTab('landing');
  };

  const showToast = (message: string, type: 'success' | 'error' | 'info' = 'success') => {
    const id = Math.random().toString(36).substring(2, 9);
    setToasts(prev => [...prev, { message, type, id }]);
    setTimeout(() => {
      setToasts(prev => prev.filter(t => t.id !== id));
    }, 4000);
  };

  return (
    <div className="min-h-screen relative flex flex-col transition-colors duration-300">
      {/* Background radial glow meshes */}
      <div className="bg-mesh" />

      {/* Global Navigation Header */}
      <header className="glass-panel sticky top-0 z-50 border-b border-white/5 px-6 py-4 flex items-center justify-between backdrop-blur-md">
        <div 
          className="flex items-center gap-3 cursor-pointer select-none group"
          onClick={() => setCurrentTab(user ? 'translate' : 'landing')}
        >
          <div className="h-10 w-10 rounded-xl bg-gradient-to-tr from-blue-500 to-indigo-600 flex items-center justify-center shadow-lg shadow-blue-500/20 group-hover:scale-105 transition-transform duration-200">
            <Languages className="h-5 w-5 text-white" />
          </div>
          <div>
            <h1 className="font-semibold text-lg tracking-tight bg-clip-text text-transparent bg-gradient-to-r from-white via-slate-200 to-slate-400 font-sans flex items-center gap-1.5 light:text-slate-900">
              LinguaM <span className="text-xs px-2 py-0.5 rounded-full bg-blue-500/10 text-blue-400 font-normal">AI RAG</span>
            </h1>
            <p className="text-[10px] text-slate-400 font-light tracking-wide light:text-slate-500">Malayalam Language Intelligence</p>
          </div>
        </div>

        {/* Action Menus */}
        <nav className="flex items-center gap-2">
          {currentTab !== 'landing' && (
            <button 
              onClick={() => setCurrentTab('landing')}
              className="px-4 py-2 text-sm text-slate-400 hover:text-white transition-colors light:text-slate-600 light:hover:text-slate-900"
            >
              Features
            </button>
          )}

          {user && (
            <>
              <button 
                onClick={() => setCurrentTab('translate')}
                className={`px-4 py-2 rounded-lg text-sm transition-all flex items-center gap-1.5 ${
                  currentTab === 'translate' 
                    ? 'bg-blue-600 text-white shadow-md shadow-blue-600/15' 
                    : 'text-slate-300 hover:bg-white/5 hover:text-white light:text-slate-700 light:hover:bg-slate-200'
                }`}
              >
                <Sparkles className="h-4 w-4" /> Translate
              </button>

              <button 
                onClick={() => setCurrentTab('user-dashboard')}
                className={`px-4 py-2 rounded-lg text-sm transition-all flex items-center gap-1.5 ${
                  currentTab === 'user-dashboard' 
                    ? 'bg-blue-600 text-white shadow-md shadow-blue-600/15' 
                    : 'text-slate-300 hover:bg-white/5 hover:text-white light:text-slate-700 light:hover:bg-slate-200'
                }`}
              >
                <UserIcon className="h-4 w-4" /> My Archive
              </button>

              {(user.role === 'super_admin' || user.role === 'translator') && (
                <button 
                  onClick={() => setCurrentTab('admin-dashboard')}
                  className={`px-4 py-2 rounded-lg text-sm transition-all flex items-center gap-1.5 ${
                    currentTab === 'admin-dashboard' 
                      ? 'bg-gradient-to-r from-emerald-600 to-teal-600 text-white shadow-md shadow-emerald-600/15' 
                      : 'text-slate-300 hover:bg-white/5 hover:text-white light:text-slate-700 light:hover:bg-slate-200'
                  }`}
                >
                  <LayoutDashboard className="h-4 w-4" /> Management
                </button>
              )}
            </>
          )}

          <div className="h-6 w-px bg-white/10 mx-2" />

          {/* Theme Toggle */}
          <button 
            onClick={toggleTheme}
            className="p-2.5 rounded-lg border border-white/5 hover:bg-white/5 text-slate-400 hover:text-white transition-colors light:text-slate-600 light:hover:bg-slate-200"
            title="Toggle Theme"
          >
            {theme === 'dark' ? <Sun className="h-4.5 w-4.5" /> : <Moon className="h-4.5 w-4.5" />}
          </button>

          {/* Login/Logout */}
          {user ? (
            <button 
              onClick={handleLogout}
              className="p-2.5 rounded-lg border border-red-500/20 hover:bg-red-500/10 text-red-400 transition-colors flex items-center gap-1.5 text-sm"
              title="Sign Out"
            >
              <LogOut className="h-4 w-4" /> <span className="hidden sm:inline">Sign Out</span>
            </button>
          ) : (
            currentTab !== 'auth' && (
              <button 
                onClick={() => setCurrentTab('auth')}
                className="px-5 py-2 rounded-xl bg-gradient-to-r from-blue-500 to-indigo-500 hover:from-blue-600 hover:to-indigo-600 text-white font-medium text-sm transition-all shadow-md shadow-blue-500/10"
              >
                Sign In
              </button>
            )
          )}
        </nav>
      </header>

      {/* Main Page Rendering Area */}
      <main className="flex-1 flex flex-col">
        {currentTab === 'landing' && (
          <LandingPage onGetStarted={() => setCurrentTab(user ? 'translate' : 'auth')} />
        )}
        
        {currentTab === 'auth' && (
          <AuthPages onLogin={handleLogin} onBack={() => setCurrentTab('landing')} showToast={showToast} />
        )}
        
        {currentTab === 'translate' && (
          <TranslatorView token={token} user={user} showToast={showToast} />
        )}
        
        {currentTab === 'user-dashboard' && (
          <UserDashboard token={token} onNavigateToTranslate={() => setCurrentTab('translate')} showToast={showToast} />
        )}
        
        {currentTab === 'admin-dashboard' && (
          <AdminDashboard token={token} user={user} showToast={showToast} />
        )}
      </main>

      {/* Elegant Toast Notifications */}
      <div className="fixed bottom-6 right-6 z-50 flex flex-col gap-2 max-w-sm pointer-events-none">
        {toasts.map(toast => (
          <div 
            key={toast.id}
            className={`pointer-events-auto px-4 py-3 rounded-xl border flex items-center gap-3 shadow-xl backdrop-blur-md animate-fade-in ${
              toast.type === 'success' 
                ? 'bg-emerald-950/80 border-emerald-500/30 text-emerald-300' 
                : toast.type === 'error'
                ? 'bg-red-950/80 border-red-500/30 text-red-300'
                : 'bg-slate-900/90 border-white/10 text-slate-200'
            }`}
          >
            <div className={`h-2 w-2 rounded-full ${
              toast.type === 'success' ? 'bg-emerald-400' : toast.type === 'error' ? 'bg-red-400' : 'bg-blue-400'
            }`} />
            <span className="text-sm font-medium">{toast.message}</span>
          </div>
        ))}
      </div>
    </div>
  );
}

export default App;
