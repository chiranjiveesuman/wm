'use client';
import Link from 'next/link';
import { Clock } from 'lucide-react';

export default function SessionExpiredPage() {
  return (
    <div className="min-h-screen bg-gradient-to-br from-amber-50 to-orange-100 flex items-center justify-center p-4">
      <div className="bg-white rounded-2xl shadow-xl w-full max-w-md p-8 text-center">
        <div className="mx-auto w-16 h-16 rounded-full bg-amber-100 flex items-center justify-center mb-4">
          <Clock className="text-amber-600" size={32} />
        </div>
        <h1 className="text-2xl font-bold text-gray-900 mb-2">Session expired</h1>
        <p className="text-gray-500 mb-6">
          Your session has ended for security reasons. Please sign in again to continue.
        </p>
        <Link
          href="/login"
          className="inline-block w-full py-2.5 bg-green-600 text-white rounded-lg hover:bg-green-700 font-medium"
        >
          Sign in again
        </Link>
        <p className="text-xs text-gray-400 mt-4">HTTP 401 — Unauthorized</p>
      </div>
    </div>
  );
}
