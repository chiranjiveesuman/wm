'use client';
import PanelLayout from '@/components/layout/PanelLayout';
import { userAPI } from '@/lib/api';
import { useEffect, useState } from 'react';
import { MessageSquare, Users, Workflow, Send, FileText, MessageCircle } from 'lucide-react';
import ChartCard from '@/components/ui/ChartCard';
import { BarChart, Bar, XAxis, YAxis, CartesianGrid, Tooltip, ResponsiveContainer } from 'recharts';
import Link from 'next/link';

export default function UserDashboard() {
  const [stats, setStats] = useState<any>(null);
  const [loading, setLoading] = useState(true);

  useEffect(() => {
    userAPI.getDashboard().then(({ data }) => setStats(data)).finally(() => setLoading(false));
  }, []);

  if (loading) return <PanelLayout><div className="p-8 text-center text-gray-500">Loading...</div></PanelLayout>;

  const cards = [
    { label: 'Total Chats', value: stats?.total_chats || 0, icon: MessageSquare, href: '/user/inbox' },
    { label: 'Active Chats', value: stats?.active_chats || 0, icon: MessageCircle, href: '/user/inbox' },
    { label: 'Contacts', value: stats?.total_contacts || 0, icon: Users, href: '/user/contacts' },
    { label: 'Flows', value: stats?.total_flows || 0, icon: Workflow, href: '/user/flows' },
    { label: 'Templates', value: stats?.total_templates || 0, icon: FileText, href: '/user/templates' },
    { label: 'Campaigns', value: stats?.total_campaigns || 0, icon: Send, href: '/user/campaigns' },
  ];

  const chartData = stats ? [
    { name: 'Total', Chats: stats.total_chats },
    { name: 'Active', Chats: stats.active_chats },
    { name: 'Resolved', Chats: stats.resolved_chats },
  ] : [];

  return (
    <PanelLayout>
      <div className="flex items-center justify-between mb-6">
        <h1 className="text-2xl font-bold">Dashboard</h1>
        <p className="text-sm text-gray-500">{stats?.messages_sent_today || 0} messages sent today</p>
      </div>

      <div className="grid grid-cols-1 md:grid-cols-2 lg:grid-cols-3 gap-4 mb-8">
        {cards.map((card) => (
          <Link key={card.label} href={card.href}>
            <div className="bg-white rounded-xl p-6 shadow-sm border hover:shadow-md transition-shadow cursor-pointer">
              <div className="flex items-center justify-between">
                <div>
                  <p className="text-sm text-gray-500">{card.label}</p>
                  <p className="text-2xl font-bold mt-1">{card.value}</p>
                </div>
                <div className="p-3 rounded-lg bg-gray-50">
                  <card.icon className="text-green-600" size={24} />
                </div>
              </div>
            </div>
          </Link>
        ))}
      </div>

      <div className="grid grid-cols-1 lg:grid-cols-2 gap-6 mb-8">
        <ChartCard title="Chat Overview" subtitle="Total, Active, and Resolved chats">
          <ResponsiveContainer width="100%" height={250}>
            <BarChart data={chartData}>
              <CartesianGrid strokeDasharray="3 3" stroke="#f0f0f0" />
              <XAxis dataKey="name" tick={{ fontSize: 12 }} />
              <YAxis tick={{ fontSize: 12 }} />
              <Tooltip />
              <Bar dataKey="Chats" fill="#22c55e" radius={[4, 4, 0, 0]} />
            </BarChart>
          </ResponsiveContainer>
        </ChartCard>

        <ChartCard title="Today" subtitle="Messages sent today">
          <div className="flex items-center justify-center h-[250px]">
            <div className="text-center">
              <p className="text-5xl font-bold text-green-600">{stats?.messages_sent_today || 0}</p>
              <p className="text-sm text-gray-500 mt-2">Messages Today</p>
            </div>
          </div>
        </ChartCard>
      </div>

      <div className="bg-white rounded-xl p-6 shadow-sm border">
        <h2 className="text-lg font-semibold mb-4">Quick Actions</h2>
        <div className="grid grid-cols-2 md:grid-cols-4 gap-4">
          <Link href="/user/inbox" className="p-4 border rounded-lg text-center hover:bg-gray-50">
            <MessageSquare className="mx-auto mb-2 text-green-600" size={24} />
            <span className="text-sm">Open Inbox</span>
          </Link>
          <Link href="/user/flows" className="p-4 border rounded-lg text-center hover:bg-gray-50">
            <Workflow className="mx-auto mb-2 text-green-600" size={24} />
            <span className="text-sm">New Flow</span>
          </Link>
          <Link href="/user/contacts" className="p-4 border rounded-lg text-center hover:bg-gray-50">
            <Users className="mx-auto mb-2 text-green-600" size={24} />
            <span className="text-sm">Add Contact</span>
          </Link>
          <Link href="/user/campaigns" className="p-4 border rounded-lg text-center hover:bg-gray-50">
            <Send className="mx-auto mb-2 text-green-600" size={24} />
            <span className="text-sm">New Campaign</span>
          </Link>
        </div>
      </div>
    </PanelLayout>
  );
}
