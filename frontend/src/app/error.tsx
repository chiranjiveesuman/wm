'use client';
import Link from 'next/link';
import { AlertTriangle } from 'lucide-react';

export default function ErrorPage({
  error,
  reset,
}: {
  error: Error & { digest?: string };
  reset: () => void;
}) {
  return (
    <div className="min-h-screen bg-gradient-to-br from-red-50 to-orange-100 flex items-center justify-center p-4">
      <div className="bg-white rounded-2xl shadow-xl w-full max-w-md p-8 text-center">
        <div className="mx-auto w-16 h-16 rounded-full bg-red-100 flex items-center justify-center mb-4">
          <AlertTriangle className="text-red-600" size={32} />
        </div>
        <h1 className="text-2xl font-bold text-gray-900 mb-2">Something went wrong</h1>
        <p className="text-gray-500 mb-6">
          An unexpected error occurred. Please try again or contact support if the problem persists.
        </p>
        <div className="space-y-2">
          <button
            onClick={reset}
            className="inline-block w-full py-2.5 bg-green-600 text-white rounded-lg hover:bg-green-700 font-medium"
          >
            Try again
          </button>
          <Link href="/" className="inline-block w-full py-2.5 text-gray-600 hover:text-gray-800 text-sm">
            Back to home
          </Link>
        </div>
        <p className="text-xs text-gray-400 mt-4">HTTP 500 — Internal Server Error</p>
      </div>
    </div>
  );
}