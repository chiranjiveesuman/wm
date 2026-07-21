'use client';
import Link from 'next/link';
import { ShieldOff } from 'lucide-react';

export default function UnauthorizedPage() {
  return (
    <div className="min-h-screen bg-gradient-to-br from-slate-50 to-slate-200 flex items-center justify-center p-4">
      <div className="bg-white rounded-2xl shadow-xl w-full max-w-md p-8 text-center">
        <div className="mx-auto w-16 h-16 rounded-full bg-slate-100 flex items-center justify-center mb-4">
          <ShieldOff className="text-slate-600" size={32} />
        </div>
        <h1 className="text-2xl font-bold text-gray-900 mb-2">Authentication required</h1>
        <p className="text-gray-500 mb-6">
          You need to be signed in to view this page.
        </p>
        <div className="space-y-2">
          <Link
            href="/login"
            className="inline-block w-full py-2.5 bg-green-600 text-white rounded-lg hover:bg-green-700 font-medium"
          >
            Sign in
          </Link>
          <Link href="/" className="inline-block w-full py-2.5 text-gray-600 hover:text-gray-800 text-sm">
            Back to home
          </Link>
        </div>
        <p className="text-xs text-gray-400 mt-4">HTTP 401 — Unauthorized</p>
      </div>
    </div>
  );
}
