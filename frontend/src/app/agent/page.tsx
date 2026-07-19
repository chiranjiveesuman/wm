'use client';
import PanelLayout from '@/components/layout/PanelLayout';
import { agentAPI } from '@/lib/api';
import { useEffect, useState } from 'react';
import { MessageSquare, CheckCircle, Clock } from 'lucide-react';
import Link from 'next/link';

export default function AgentDashboard() {
  const [data, setData] = useState<any>(null);
  const [loading, setLoading] = useState(true);

  useEffect(() => {
    agentAPI.getDashboard().then(({ data }) => setData(data)).finally(() => setLoading(false));
  }, []);

  if (loading) return <PanelLayout><div className="p-8 text-center text-gray-500">Loading...</div></PanelLayout>;

  const cards = [
    { label: 'Assigned Chats', value: data?.total_assigned || 0, icon: MessageSquare, color: 'blue' },
    { label: 'Active Chats', value: data?.active_chats || 0, icon: Clock, color: 'green' },
    { label: 'Resolved', value: data?.resolved_chats || 0, icon: CheckCircle, color: 'purple' },
  ];

  return (
    <PanelLayout>
      <h1 className="text-2xl font-bold mb-6">Agent Dashboard</h1>

      <div className="grid grid-cols-1 md:grid-cols-3 gap-4 mb-8">
        {cards.map((card) => (
          <div key={card.label} className="bg-white rounded-xl p-6 shadow-sm border">
            <div className="flex items-center justify-between">
              <div>
                <p className="text-sm text-gray-500">{card.label}</p>
                <p className="text-2xl font-bold mt-1">{card.value}</p>
              </div>
              <card.icon className="text-green-600" size={24} />
            </div>
          </div>
        ))}
      </div>

      <div className="bg-white rounded-xl p-6 shadow-sm border">
        <h2 className="text-lg font-semibold mb-4">Quick Actions</h2>
        <Link href="/agent/inbox"
          className="inline-flex items-center gap-2 px-4 py-2 bg-green-600 text-white rounded-lg hover:bg-green-700">
          <MessageSquare size={18} /> Open Inbox
        </Link>
      </div>
    </PanelLayout>
  );
}
