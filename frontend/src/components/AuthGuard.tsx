'use client';
import { useAuthStore } from '@/store/auth';
import { useRouter, usePathname } from 'next/navigation';
import { useEffect } from 'react';

const publicPaths = [
  '/login', '/register', '/',
  '/forgot-password', '/reset-password', '/verify-email',
  '/accept-invite', '/session-expired', '/unauthorized', '/forbidden',
];

export default function AuthGuard({ children }: { children: React.ReactNode }) {
  const { user, isLoading } = useAuthStore();
  const router = useRouter();
  const pathname = usePathname();

  useEffect(() => {
    if (isLoading) return;
    if (!user && !publicPaths.includes(pathname)) {
      router.push('/login');
    }
    if (user && publicPaths.includes(pathname)) {
      router.push(user.role === 'admin' ? '/admin' : user.role === 'agent' ? '/agent' : '/user');
    }
  }, [user, isLoading, pathname, router]);

  if (isLoading) {
    return (
      <div className="min-h-screen flex items-center justify-center">
        <div className="text-center">
          <div className="w-8 h-8 border-2 border-green-600 border-t-transparent rounded-full animate-spin mx-auto mb-2" />
          <p className="text-sm text-gray-500">Loading...</p>
        </div>
      </div>
    );
  }

  return <>{children}</>;
}
