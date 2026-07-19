'use client';
import PanelLayout from '@/components/layout/PanelLayout';
import { useAuthStore } from '@/store/auth';
import { Copy, Key, Shield, Code } from 'lucide-react';
import toast from 'react-hot-toast';

export default function APIAccessPage() {
  const user = useAuthStore((s) => s.user);

  const copyToClipboard = (text: string) => {
    navigator.clipboard.writeText(text);
    toast.success('Copied to clipboard');
  };

  return (
    <PanelLayout>
      <h1 className="text-2xl font-bold mb-6">API Access</h1>

      <div className="grid grid-cols-1 lg:grid-cols-2 gap-6">
        <div className="bg-white rounded-xl border p-6">
          <div className="flex items-center gap-2 mb-4">
            <Key size={20} className="text-green-600" />
            <h2 className="text-lg font-semibold">Your API Key</h2>
          </div>
          <div className="flex items-center gap-2 p-3 bg-gray-50 rounded-lg">
            <code className="flex-1 text-sm font-mono break-all">{user?.api_key || 'No API key'}</code>
            {user?.api_key && (
              <button onClick={() => copyToClipboard(user.api_key!)}
                className="p-2 hover:bg-gray-200 rounded-lg">
                <Copy size={16} />
              </button>
            )}
          </div>
          <p className="text-sm text-gray-500 mt-2">Use this key to authenticate your API requests</p>
        </div>

        <div className="bg-white rounded-xl border p-6">
          <div className="flex items-center gap-2 mb-4">
            <Shield size={20} className="text-green-600" />
            <h2 className="text-lg font-semibold">API Documentation</h2>
          </div>
          <div className="space-y-3">
            <div>
              <p className="text-sm font-medium mb-1">Base URL</p>
              <code className="text-xs bg-gray-50 p-2 block rounded">http://localhost:8000/api</code>
            </div>
            <div>
              <p className="text-sm font-medium mb-1">Authentication</p>
              <code className="text-xs bg-gray-50 p-2 block rounded">Authorization: Bearer YOUR_API_KEY</code>
            </div>
          </div>
        </div>

        <div className="lg:col-span-2 bg-white rounded-xl border p-6">
          <div className="flex items-center gap-2 mb-4">
            <Code size={20} className="text-green-600" />
            <h2 className="text-lg font-semibold">Quick Start</h2>
          </div>
          <div className="space-y-4">
            <div>
              <p className="text-sm font-medium mb-2">Send a WhatsApp message via API:</p>
              <pre className="bg-gray-900 text-green-400 p-4 rounded-lg text-xs overflow-x-auto">
{`curl -X POST http://localhost:8000/api/whatsapp/send-message \\
  -H "Authorization: Bearer YOUR_API_KEY" \\
  -H "Content-Type: application/json" \\
  -d '{
    "phone_number_id": "YOUR_PHONE_NUMBER_ID",
    "to": "RECIPIENT_PHONE",
    "type": "text",
    "content": "Hello from WhatsCRM API!",
    "access_token": "WHATSAPP_ACCESS_TOKEN"
  }'`}
              </pre>
            </div>
            <div>
              <p className="text-sm font-medium mb-2">Get contacts list:</p>
              <pre className="bg-gray-900 text-green-400 p-4 rounded-lg text-xs overflow-x-auto">
{`curl http://localhost:8000/api/user/contacts \\
  -H "Authorization: Bearer YOUR_API_KEY"`}
              </pre>
            </div>
          </div>
        </div>
      </div>
    </PanelLayout>
  );
}
