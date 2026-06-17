import React, { useState } from 'react';
import { Mail, Lock, User, UserCheck, ShieldCheck, Eye, EyeOff, HelpCircle, ArrowLeft } from 'lucide-react';
import type { User as UserType } from '../App';

interface AuthPagesProps {
  onLogin: (token: string, user: UserType) => void;
  onBack: () => void;
  showToast: (msg: string, type?: 'success' | 'error' | 'info') => void;
}

export default function AuthPages({ onLogin, onBack, showToast }: AuthPagesProps) {
  const [isLogin, setIsLogin] = useState(true);
  const [showPassword, setShowPassword] = useState(false);
  const [isLoading, setIsLoading] = useState(false);

  // Form Fields
  const [name, setName] = useState('');
  const [email, setEmail] = useState('');
  const [password, setPassword] = useState('');
  const [role, setRole] = useState('user'); // user, translator, super_admin

  const handleSubmit = async (e: React.FormEvent) => {
    e.preventDefault();
    setIsLoading(true);

    const payload = isLogin ? { email, password } : { name, email, password, role };
    const url = isLogin ? '/api/auth/login' : '/api/auth/register';

    try {
      const response = await fetch(`http://localhost:5000${url}`, {
        method: 'POST',
        headers: {
          'Content-Type': 'application/json'
        },
        body: JSON.stringify(payload)
      });

      const data = await response.json();

      if (response.ok) {
        onLogin(data.access_token, data.user);
      } else {
        showToast(data.error || 'Authentication failed', 'error');
      }
    } catch (err) {
      // Backend offline fallback simulation
      showToast('Flask backend offline. Initializing offline developer session...', 'info');
      
      // Generate a mock login session for evaluation
      const mockUser: UserType = {
        id: 999,
        name: isLogin ? (email.split('@')[0] || 'Developer') : name,
        email: email || 'developer@linguam.ai',
        role: isLogin ? (email.includes('admin') ? 'super_admin' : email.includes('translator') ? 'translator' : 'user') : role,
        created_at: new Date().toISOString()
      };
      
      onLogin('mock-jwt-token-xyz', mockUser);
    } finally {
      setIsLoading(false);
    }
  };

  return (
    <div className="flex-1 flex items-center justify-center p-6 min-h-[80vh]">
      <div className="glass-panel w-full max-w-md p-8 rounded-3xl relative overflow-hidden border border-white/5">
        <div className="absolute top-0 right-0 w-48 h-48 bg-blue-500/10 rounded-full blur-2xl -z-10" />
        
        {/* Back Button */}
        <button 
          onClick={onBack}
          className="inline-flex items-center gap-1 text-slate-400 hover:text-white text-xs mb-6 transition-colors"
        >
          <ArrowLeft className="h-3 w-3" /> Back
        </button>

        <div className="text-center mb-6">
          <h2 className="text-2xl font-bold font-sans">
            {isLogin ? 'Welcome Back' : 'Create Account'}
          </h2>
          <p className="text-xs text-slate-400 mt-1.5 light:text-slate-500">
            {isLogin 
              ? 'Access the vernicular translation pipeline' 
              : 'Register to unlock histories and memory integrations'}
          </p>
        </div>

        <form onSubmit={handleSubmit} className="flex flex-col gap-4">
          {/* Name Field (Register Only) */}
          {!isLogin && (
            <div className="flex flex-col gap-1.5">
              <label className="text-xs text-slate-400 font-medium">Full Name</label>
              <div className="relative">
                <User className="absolute left-3 top-3.5 h-4.5 w-4.5 text-slate-500" />
                <input 
                  type="text"
                  required
                  placeholder="Enter full name"
                  value={name}
                  onChange={(e) => setName(e.target.value)}
                  className="glass-input w-full pl-10 pr-4 py-3 rounded-xl text-sm"
                />
              </div>
            </div>
          )}

          {/* Email Field */}
          <div className="flex flex-col gap-1.5">
            <label className="text-xs text-slate-400 font-medium">Email Address</label>
            <div className="relative">
              <Mail className="absolute left-3 top-3.5 h-4.5 w-4.5 text-slate-500" />
              <input 
                type="email"
                required
                placeholder="you@domain.com"
                value={email}
                onChange={(e) => setEmail(e.target.value)}
                className="glass-input w-full pl-10 pr-4 py-3 rounded-xl text-sm"
              />
            </div>
            {isLogin && (
              <p className="text-[10px] text-slate-500 leading-normal mt-0.5">
                Tip: Enter email containing <code className="text-blue-400">admin</code> or <code className="text-emerald-400">translator</code> to bypass role locks during offline simulation.
              </p>
            )}
          </div>

          {/* Password Field */}
          <div className="flex flex-col gap-1.5">
            <div className="flex justify-between items-center">
              <label className="text-xs text-slate-400 font-medium">Password</label>
              {isLogin && (
                <button 
                  type="button"
                  onClick={() => showToast('Enter any password in simulation mode.', 'info')}
                  className="text-[10px] text-blue-400 hover:underline"
                >
                  Forgot Password?
                </button>
              )}
            </div>
            <div className="relative">
              <Lock className="absolute left-3 top-3.5 h-4.5 w-4.5 text-slate-500" />
              <input 
                type={showPassword ? 'text' : 'password'}
                required
                placeholder="••••••••"
                value={password}
                onChange={(e) => setPassword(e.target.value)}
                className="glass-input w-full pl-10 pr-10 py-3 rounded-xl text-sm"
              />
              <button 
                type="button"
                onClick={() => setShowPassword(!showPassword)}
                className="absolute right-3 top-3.5 text-slate-500 hover:text-white"
              >
                {showPassword ? <EyeOff className="h-4.5 w-4.5" /> : <Eye className="h-4.5 w-4.5" />}
              </button>
            </div>
          </div>

          {/* Role Selection (Register Only) */}
          {!isLogin && (
            <div className="flex flex-col gap-1.5">
              <label className="text-xs text-slate-400 font-medium">Select Platform Role</label>
              <div className="grid grid-cols-3 gap-2">
                {[
                  { value: 'user', label: 'User', icon: <UserCheck className="h-4 w-4" /> },
                  { value: 'translator', label: 'Translator', icon: <Eye className="h-4 w-4" /> },
                  { value: 'super_admin', label: 'Admin', icon: <ShieldCheck className="h-4 w-4" /> }
                ].map(r => (
                  <button
                    key={r.value}
                    type="button"
                    onClick={() => setRole(r.value)}
                    className={`py-2 px-3 rounded-xl border text-xs flex flex-col items-center justify-center gap-1.5 transition-all ${
                      role === r.value 
                        ? 'border-blue-500/50 bg-blue-500/10 text-blue-400' 
                        : 'border-white/5 bg-white/2 hover:bg-white/5 text-slate-400'
                    }`}
                  >
                    {r.icon}
                    <span>{r.label}</span>
                  </button>
                ))}
              </div>
            </div>
          )}

          {/* Submit Button */}
          <button 
            type="submit"
            disabled={isLoading}
            className="w-full mt-2 py-3 rounded-xl bg-gradient-to-r from-blue-500 to-indigo-600 hover:from-blue-600 hover:to-indigo-700 text-white text-sm font-semibold transition-all shadow-md shadow-blue-500/10 flex items-center justify-center"
          >
            {isLoading ? 'Processing...' : isLogin ? 'Sign In' : 'Create Account'}
          </button>
        </form>

        <div className="mt-6 text-center text-xs text-slate-500">
          {isLogin ? (
            <p>
              New to LinguaM?{' '}
              <button 
                onClick={() => setIsLogin(false)}
                className="text-blue-400 hover:underline font-semibold"
              >
                Sign Up
              </button>
            </p>
          ) : (
            <p>
              Already have an account?{' '}
              <button 
                onClick={() => setIsLogin(true)}
                className="text-blue-400 hover:underline font-semibold"
              >
                Sign In
              </button>
            </p>
          )}
        </div>
      </div>
    </div>
  );
}
