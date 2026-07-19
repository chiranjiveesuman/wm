'use client';
import Link from 'next/link';
import { usePathname, useRouter } from 'next/navigation';
import { useAuthStore } from '@/store/auth';
import { useState } from 'react';

const adminLinks = [
  { href: '/admin', label: 'Dashboard', icon: 'LayoutDashboard' },
  { href: '/admin/users', label: 'Users', icon: 'Users' },
  { href: '/admin/plans', label: 'Plans', icon: 'CreditCard' },
  { href: '/admin/orders', label: 'Orders', icon: 'ShoppingCart' },
  { href: '/admin/messages', label: 'Messages', icon: 'Mail' },
  { href: '/admin/analytics', label: 'Analytics', icon: 'BarChart3' },
  { href: '/admin/settings', label: 'Settings', icon: 'Settings' },
];

const userLinks = [
  { href: '/user', label: 'Dashboard', icon: 'LayoutDashboard' },
  { href: '/user/inbox', label: 'Inbox', icon: 'MessageSquare' },
  { href: '/user/contacts', label: 'Contacts', icon: 'Users' },
  { href: '/user/flows', label: 'Flow Builder', icon: 'Workflow' },
  { href: '/user/templates', label: 'Templates', icon: 'FileText' },
  { href: '/user/campaigns', label: 'Campaigns', icon: 'Send' },
  { href: '/user/webhooks', label: 'Webhooks', icon: 'Webhook' },
  { href: '/user/api', label: 'API Access', icon: 'Key' },
  { href: '/user/settings', label: 'Settings', icon: 'Settings' },
];

const agentLinks = [
  { href: '/agent', label: 'Dashboard', icon: 'LayoutDashboard' },
  { href: '/agent/inbox', label: 'Inbox', icon: 'MessageSquare' },
];

import {
  LayoutDashboard, Users, CreditCard, ShoppingCart, Settings,
  MessageSquare, Workflow, FileText, Send, Webhook, Key, Mail, BarChart3,
  Menu, X, LogOut
} from 'lucide-react';

const iconComponents: Record<string, any> = {
  LayoutDashboard, Users, CreditCard, ShoppingCart, Settings,
  MessageSquare, Workflow, FileText, Send, Webhook, Key, Mail, BarChart3,
};

export default function Sidebar() {
  const pathname = usePathname();
  const router = useRouter();
  const { user, logout } = useAuthStore();
  const [open, setOpen] = useState(false);

  const handleLogout = () => {
    logout();
    router.push('/login');
  };

  const links = user?.role === 'admin' ? adminLinks
    : user?.role === 'agent' ? agentLinks
    : userLinks;

  const panelName = user?.role === 'admin' ? 'Admin'
    : user?.role === 'agent' ? 'Agent'
    : 'User';

  return (
    <>
      <button
        className="lg:hidden fixed top-4 left-4 z-50 p-2 rounded-md bg-white shadow"
        onClick={() => setOpen(!open)}
      >
        {open ? <X size={20} /> : <Menu size={20} />}
      </button>

      <aside className={`fixed lg:static inset-y-0 left-0 z-40 w-64 bg-white border-r transform transition-transform duration-200 ${open ? 'translate-x-0' : '-translate-x-full lg:translate-x-0'} flex flex-col`}>
        <div className="p-4 border-b">
          <Link href="/" className="text-xl font-bold text-green-600">WhatsCRM</Link>
          <p className="text-xs text-gray-500 mt-1 capitalize">{panelName} Panel</p>
        </div>

        <nav className="flex-1 p-2 space-y-1 overflow-y-auto">
          {links.map((link) => {
            const Icon = iconComponents[link.icon];
            const isActive = pathname === link.href || pathname.startsWith(link.href + '/');
            return (
              <Link
                key={link.href}
                href={link.href}
                onClick={() => setOpen(false)}
                className={`flex items-center gap-3 px-3 py-2.5 rounded-lg text-sm transition-colors ${
                  isActive ? 'bg-green-50 text-green-700 font-medium' : 'text-gray-600 hover:bg-gray-50'
                }`}
              >
                {Icon && <Icon size={18} />}
                {link.label}
              </Link>
            );
          })}
        </nav>

        <div className="p-4 border-t">
          <div className="flex items-center gap-3 mb-3">
            <div className="w-8 h-8 rounded-full bg-green-500 flex items-center justify-center text-white text-sm font-medium">
              {user?.name?.[0]?.toUpperCase()}
            </div>
            <div className="flex-1 min-w-0">
              <p className="text-sm font-medium truncate">{user?.name}</p>
              <p className="text-xs text-gray-500 truncate">{user?.email}</p>
            </div>
          </div>
          <button
            onClick={logout}
            className="flex items-center gap-2 text-sm text-red-600 hover:text-red-700 w-full px-2 py-1.5 rounded"
          >
            <LogOut size={16} /> Logout
          </button>
        </div>
      </aside>
    </>
  );
}
