'use client';
import PanelLayout from '@/components/layout/PanelLayout';
import { adminAPI } from '@/lib/api';
import { useEffect, useState } from 'react';
import { Mail, Eye } from 'lucide-react';
import StatusBadge from '@/components/ui/StatusBadge';
import Modal from '@/components/ui/Modal';

export default function AdminMessagesPage() {
  const [messages, setMessages] = useState<any[]>([]);
  const [loading, setLoading] = useState(true);
  const [selected, setSelected] = useState<any>(null);

  useEffect(() => {
    adminAPI.getMessages({ limit: 100 }).then(({ data }) => setMessages(data.items || [])).finally(() => setLoading(false));
  }, []);

  if (loading) return <PanelLayout><div className="p-8 text-center text-gray-500">Loading...</div></PanelLayout>;

  return (
    <PanelLayout>
      <h1 className="text-2xl font-bold mb-6">Contact Messages</h1>
      <div className="bg-white rounded-xl border">
        <div className="divide-y">
          {messages.length === 0 ? (
            <div className="p-12 text-center text-gray-500">
              <Mail size={48} className="mx-auto mb-3 text-gray-300" />
              <p>No messages yet</p>
            </div>
          ) : messages.map((m: any) => (
            <div key={m.id} className="p-4 flex items-center justify-between hover:bg-gray-50 cursor-pointer" onClick={() => setSelected(m)}>
              <div className="flex items-center gap-3">
                <div className="w-10 h-10 rounded-full bg-purple-100 flex items-center justify-center text-purple-700 font-medium">
                  {m.name?.[0]?.toUpperCase()}
                </div>
                <div>
                  <p className="font-medium">{m.name}</p>
                  <p className="text-sm text-gray-500">{m.email} · {m.subject}</p>
                  <p className="text-xs text-gray-400 truncate max-w-md">{m.message}</p>
                </div>
              </div>
              <div className="flex items-center gap-3">
                <StatusBadge status={m.is_read ? 'Read' : 'New'} />
                <Eye size={16} className="text-gray-400" />
              </div>
            </div>
          ))}
        </div>
      </div>

      <Modal isOpen={!!selected} onClose={() => setSelected(null)} title="Message Details">
        {selected && (
          <div className="space-y-4">
            <div className="grid grid-cols-2 gap-4 text-sm">
              <div>
                <p className="text-gray-500">Name</p>
                <p className="font-medium">{selected.name}</p>
              </div>
              <div>
                <p className="text-gray-500">Email</p>
                <p className="font-medium">{selected.email}</p>
              </div>
              <div>
                <p className="text-gray-500">Subject</p>
                <p className="font-medium">{selected.subject}</p>
              </div>
              <div>
                <p className="text-gray-500">Date</p>
                <p className="font-medium">{new Date(selected.created_at).toLocaleString()}</p>
              </div>
            </div>
            <div>
              <p className="text-sm text-gray-500 mb-1">Message</p>
              <div className="bg-gray-50 rounded-lg p-4">
                <p className="text-sm whitespace-pre-wrap">{selected.message}</p>
              </div>
            </div>
          </div>
        )}
      </Modal>
    </PanelLayout>
  );
}
