'use client';
import { useAuthStore } from '@/store/auth';
import { useRouter } from 'next/navigation';
import { useEffect, useState } from 'react';
import toast from 'react-hot-toast';
import Link from 'next/link';
import { authAPI } from '@/lib/api';

export default function LoginPage() {
  const [email, setEmail] = useState('');
  const [password, setPassword] = useState('');
  const [loading, setLoading] = useState(false);
  const [requires2fa, setRequires2fa] = useState(false);
  const [tempToken, setTempToken] = useState('');
  const [code, setCode] = useState('');
  const { user, login, setAuth } = useAuthStore();
  const router = useRouter();

  useEffect(() => {
    if (user) {
      router.push(user.role === 'admin' ? '/admin' : user.role === 'agent' ? '/agent' : '/user');
    }
  }, [user, router]);

  const handleSubmit = async (e: React.FormEvent) => {
    e.preventDefault();
    setLoading(true);
    try {
      if (requires2fa) {
        const { data } = await authAPI.verify2faLogin(tempToken, code);
        setAuth(data.user, data.access_token);
        toast.success('Login successful');
        return;
      }
      const result = await login(email, password);
      if (result?.requires_2fa) {
        setRequires2fa(true);
        setTempToken(result.temp_token || '');
        toast('Enter your authenticator code', { icon: '🔐' });
        return;
      }
      toast.success('Login successful');
    } catch (err: any) {
      toast.error(err.response?.data?.detail || 'Login failed');
    } finally {
      setLoading(false);
    }
  };

  return (
    <div className="min-h-screen bg-gradient-to-br from-green-50 to-emerald-100 flex items-center justify-center p-4">
      <div className="bg-white rounded-2xl shadow-xl w-full max-w-md p-8">
        <div className="text-center mb-8">
          <h1 className="text-3xl font-bold text-green-600">WhatsCRM</h1>
          <p className="text-gray-500 mt-2">
            {requires2fa ? 'Two-factor authentication' : 'Sign in to your account'}
          </p>
        </div>

        <form onSubmit={handleSubmit} className="space-y-4">
          {!requires2fa ? (
            <>
              <div>
                <label className="block text-sm font-medium text-gray-700 mb-1">Email</label>
                <input
                  type="email" required value={email} onChange={(e) => setEmail(e.target.value)}
                  className="w-full px-4 py-2.5 border rounded-lg focus:ring-2 focus:ring-green-500 focus:border-green-500 outline-none"
                  placeholder="admin@admin.com"
                />
              </div>
              <div>
                <label className="block text-sm font-medium text-gray-700 mb-1">Password</label>
                <input
                  type="password" required value={password} onChange={(e) => setPassword(e.target.value)}
                  className="w-full px-4 py-2.5 border rounded-lg focus:ring-2 focus:ring-green-500 focus:border-green-500 outline-none"
                  placeholder="Password@123"
                />
              </div>
            </>
          ) : (
            <div>
              <label className="block text-sm font-medium text-gray-700 mb-1">Authenticator code</label>
              <input
                type="text" inputMode="numeric" pattern="[0-9]*" maxLength={8} required
                value={code} onChange={(e) => setCode(e.target.value.replace(/\s/g, ''))}
                className="w-full px-4 py-2.5 border rounded-lg focus:ring-2 focus:ring-green-500 focus:border-green-500 outline-none tracking-widest text-center text-lg"
                placeholder="000000" autoFocus
              />
              <p className="text-xs text-gray-400 mt-1">Open your authenticator app and enter the 6-digit code.</p>
            </div>
          )}
          <button
            type="submit" disabled={loading}
            className="w-full py-2.5 bg-green-600 text-white rounded-lg hover:bg-green-700 font-medium disabled:opacity-50"
          >
            {loading ? 'Please wait...' : requires2fa ? 'Verify & Sign In' : 'Sign In'}
          </button>
          {requires2fa && (
            <button
              type="button"
              onClick={() => { setRequires2fa(false); setTempToken(''); setCode(''); }}
              className="w-full text-sm text-gray-500 hover:text-gray-700"
            >
              ← Back to password
            </button>
          )}
        </form>

        <div className="mt-6 text-center space-y-2">
          <Link href="/forgot-password" className="block text-sm text-gray-500 hover:underline">Forgot password?</Link>
          <Link href="/register" className="text-sm text-green-600 hover:underline">Create an account</Link>
        </div>

        {!requires2fa && (
          <div className="mt-6 p-4 bg-gray-50 rounded-lg">
            <p className="text-xs text-gray-500 font-medium mb-2">Demo Credentials:</p>
            <div className="text-xs text-gray-400 space-y-1">
              <p><b>Admin:</b> admin@admin.com / Password@123</p>
              <p><b>User:</b> user@user.com / password</p>
              <p><b>Agent:</b> john@agent.com / password</p>
            </div>
          </div>
        )}
      </div>
    </div>
  );
}
