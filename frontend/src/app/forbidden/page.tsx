'use client';
import Link from 'next/link';
import { Ban } from 'lucide-react';
import { useAuthStore } from '@/store/auth';

export default function ForbiddenPage() {
  const { user } = useAuthStore();
  const home = !user ? '/' : user.role === 'admin' ? '/admin' : user.role === 'agent' ? '/agent' : '/user';

  return (
    <div className="min-h-screen bg-gradient-to-br from-red-50 to-rose-100 flex items-center justify-center p-4">
      <div className="bg-white rounded-2xl shadow-xl w-full max-w-md p-8 text-center">
        <div className="mx-auto w-16 h-16 rounded-full bg-red-100 flex items-center justify-center mb-4">
          <Ban className="text-red-600" size={32} />
        </div>
        <h1 className="text-2xl font-bold text-gray-900 mb-2">Access denied</h1>
        <p className="text-gray-500 mb-6">
          You do not have permission to access this resource. Contact your administrator if you believe this is a mistake.
        </p>
        <Link
          href={home}
          className="inline-block w-full py-2.5 bg-green-600 text-white rounded-lg hover:bg-green-700 font-medium"
        >
          Go back
        </Link>
        <p className="text-xs text-gray-400 mt-4">HTTP 403 — Forbidden</p>
      </div>
    </div>
  );
}
