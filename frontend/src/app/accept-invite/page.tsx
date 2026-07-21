'use client';
import { useEffect, useState, Suspense } from 'react';
import { useRouter, useSearchParams } from 'next/navigation';
import Link from 'next/link';
import toast from 'react-hot-toast';
import { authAPI } from '@/lib/api';
import { useAuthStore } from '@/store/auth';

function AcceptInviteForm() {
  const params = useSearchParams();
  const token = params.get('token') || '';
  const router = useRouter();
  const { setAuth } = useAuthStore();
  const [invite, setInvite] = useState<{ email: string; name: string; role: string } | null>(null);
  const [error, setError] = useState('');
  const [name, setName] = useState('');
  const [password, setPassword] = useState('');
  const [confirm, setConfirm] = useState('');
  const [loading, setLoading] = useState(false);

  useEffect(() => {
    if (!token) {
      setError('Missing invite token');
      return;
    }
    authAPI.getInvite(token)
      .then(({ data }) => {
        setInvite(data);
        setName(data.name || '');
      })
      .catch(() => setError('Invite not found or already used'));
  }, [token]);

  const handleSubmit = async (e: React.FormEvent) => {
    e.preventDefault();
    if (password !== confirm) {
      toast.error('Passwords do not match');
      return;
    }
    setLoading(true);
    try {
      const { data } = await authAPI.acceptInvite(token, password, name);
      setAuth(data.user, data.access_token);
      toast.success('Welcome! Account activated.');
      const role = data.user?.role;
      router.push(role === 'admin' ? '/admin' : role === 'agent' ? '/agent' : '/user');
    } catch (err: any) {
      toast.error(err.response?.data?.detail || 'Could not accept invite');
    } finally {
      setLoading(false);
    }
  };

  if (error) {
    return (
      <div className="text-center space-y-4">
        <p className="text-red-600">{error}</p>
        <Link href="/login" className="text-green-600 hover:underline text-sm">Go to login</Link>
      </div>
    );
  }

  if (!invite) {
    return <p className="text-center text-gray-500">Loading invite…</p>;
  }

  return (
    <form onSubmit={handleSubmit} className="space-y-4">
      <div className="p-3 bg-green-50 rounded-lg text-sm text-green-800">
        Invited as <strong className="capitalize">{invite.role}</strong> — {invite.email}
      </div>
      <div>
        <label className="block text-sm font-medium text-gray-700 mb-1">Your name</label>
        <input type="text" required value={name} onChange={(e) => setName(e.target.value)}
          className="w-full px-4 py-2.5 border rounded-lg focus:ring-2 focus:ring-green-500 outline-none" />
      </div>
      <div>
        <label className="block text-sm font-medium text-gray-700 mb-1">Password</label>
        <input type="password" required minLength={6} value={password} onChange={(e) => setPassword(e.target.value)}
          className="w-full px-4 py-2.5 border rounded-lg focus:ring-2 focus:ring-green-500 outline-none" />
      </div>
      <div>
        <label className="block text-sm font-medium text-gray-700 mb-1">Confirm password</label>
        <input type="password" required minLength={6} value={confirm} onChange={(e) => setConfirm(e.target.value)}
          className="w-full px-4 py-2.5 border rounded-lg focus:ring-2 focus:ring-green-500 outline-none" />
      </div>
      <button type="submit" disabled={loading}
        className="w-full py-2.5 bg-green-600 text-white rounded-lg hover:bg-green-700 font-medium disabled:opacity-50">
        {loading ? 'Activating…' : 'Accept invite'}
      </button>
    </form>
  );
}

export default function AcceptInvitePage() {
  return (
    <div className="min-h-screen bg-gradient-to-br from-green-50 to-emerald-100 flex items-center justify-center p-4">
      <div className="bg-white rounded-2xl shadow-xl w-full max-w-md p-8">
        <div className="text-center mb-8">
          <h1 className="text-3xl font-bold text-green-600">WhatsCRM</h1>
          <p className="text-gray-500 mt-2">Accept your invitation</p>
        </div>
        <Suspense fallback={<p className="text-center text-gray-500">Loading…</p>}>
          <AcceptInviteForm />
        </Suspense>
      </div>
    </div>
  );
}
