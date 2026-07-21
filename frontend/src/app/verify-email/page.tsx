'use client';
import { Suspense, useEffect, useState } from 'react';
import { useSearchParams } from 'next/navigation';
import Link from 'next/link';
import toast from 'react-hot-toast';
import { authAPI } from '@/lib/api';

function VerifyEmailInner() {
  const params = useSearchParams();
  const token = params.get('token') || '';
  const [status, setStatus] = useState<'idle' | 'loading' | 'ok' | 'error'>('idle');
  const [email, setEmail] = useState('');
  const [otp, setOtp] = useState('');
  const [otpLoading, setOtpLoading] = useState(false);

  useEffect(() => {
    if (!token) return;
    setStatus('loading');
    authAPI.verifyEmail(token)
      .then(() => setStatus('ok'))
      .catch(() => setStatus('error'));
  }, [token]);

  const handleOtp = async (e: React.FormEvent) => {
    e.preventDefault();
    setOtpLoading(true);
    try {
      await authAPI.verifyOtp(email, otp);
      setStatus('ok');
      toast.success('Email verified');
    } catch (err: any) {
      toast.error(err.response?.data?.detail || 'Invalid OTP');
    } finally {
      setOtpLoading(false);
    }
  };

  return (
    <div className="space-y-6">
      {token && status === 'loading' && <p className="text-center text-gray-500">Verifying…</p>}
      {status === 'ok' && (
        <div className="text-center space-y-3">
          <p className="text-green-600 font-medium">Email verified successfully!</p>
          <Link href="/login" className="text-sm text-green-600 hover:underline">Continue to login</Link>
        </div>
      )}
      {status === 'error' && token && (
        <p className="text-center text-red-600 text-sm">Invalid or expired verification link.</p>
      )}

      {status !== 'ok' && (
        <form onSubmit={handleOtp} className="space-y-3 border-t pt-6">
          <p className="text-sm text-gray-600">Or enter the 6-digit code from your email:</p>
          <input type="email" required placeholder="Email" value={email}
            onChange={(e) => setEmail(e.target.value)}
            className="w-full px-4 py-2.5 border rounded-lg focus:ring-2 focus:ring-green-500 outline-none" />
          <input type="text" required maxLength={8} placeholder="OTP code" value={otp}
            onChange={(e) => setOtp(e.target.value.replace(/\s/g, ''))}
            className="w-full px-4 py-2.5 border rounded-lg focus:ring-2 focus:ring-green-500 outline-none tracking-widest text-center" />
          <button type="submit" disabled={otpLoading}
            className="w-full py-2.5 bg-green-600 text-white rounded-lg hover:bg-green-700 disabled:opacity-50">
            {otpLoading ? 'Verifying…' : 'Verify OTP'}
          </button>
        </form>
      )}
    </div>
  );
}

export default function VerifyEmailPage() {
  return (
    <div className="min-h-screen bg-gradient-to-br from-green-50 to-emerald-100 flex items-center justify-center p-4">
      <div className="bg-white rounded-2xl shadow-xl w-full max-w-md p-8">
        <div className="text-center mb-6">
          <h1 className="text-3xl font-bold text-green-600">WhatsCRM</h1>
          <p className="text-gray-500 mt-2">Verify your email</p>
        </div>
        <Suspense fallback={<p className="text-center text-gray-500">Loading…</p>}>
          <VerifyEmailInner />
        </Suspense>
      </div>
    </div>
  );
}
