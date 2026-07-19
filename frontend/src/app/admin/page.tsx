'use client';
import PanelLayout from '@/components/layout/PanelLayout';
import { adminAPI } from '@/lib/api';
import { useEffect, useState } from 'react';
import { Users, CreditCard, ShoppingCart, MessageSquare, DollarSign, TrendingUp } from 'lucide-react';
import ChartCard from '@/components/ui/ChartCard';
import { BarChart, Bar, XAxis, YAxis, CartesianGrid, Tooltip, ResponsiveContainer } from 'recharts';
import StatusBadge from '@/components/ui/StatusBadge';
import Link from 'next/link';

export default function AdminDashboard() {
  const [data, setData] = useState<any>(null);
  const [loading, setLoading] = useState(true);

  useEffect(() => {
    adminAPI.getDashboard().then(({ data }) => setData(data)).finally(() => setLoading(false));
  }, []);

  if (loading) return <PanelLayout><div className="p-8 text-center text-gray-500">Loading...</div></PanelLayout>;

  const cardBg: Record<string, string> = {
    blue: 'bg-blue-50', green: 'bg-green-50', purple: 'bg-purple-50',
    orange: 'bg-orange-50', indigo: 'bg-indigo-50', pink: 'bg-pink-50',
  };
  const cardText: Record<string, string> = {
    blue: 'text-blue-600', green: 'text-green-600', purple: 'text-purple-600',
    orange: 'text-orange-600', indigo: 'text-indigo-600', pink: 'text-pink-600',
  };

  const cards = [
    { label: 'Total Users', value: data?.total_users || 0, icon: Users, color: 'blue' },
    { label: 'Total Revenue', value: `$${data?.total_revenue || 0}`, icon: DollarSign, color: 'green' },
    { label: 'Active Chats', value: data?.active_chats || 0, icon: MessageSquare, color: 'purple' },
    { label: 'Total Orders', value: data?.total_orders || 0, icon: ShoppingCart, color: 'orange' },
    { label: 'Total Plans', value: data?.total_plans || 0, icon: CreditCard, color: 'indigo' },
    { label: 'Total Flows', value: data?.total_flows || 0, icon: TrendingUp, color: 'pink' },
  ];

  const overviewData = data ? [
    { name: 'Users', value: data.total_users },
    { name: 'Chats', value: data.total_chats },
    { name: 'Contacts', value: data.total_contacts },
    { name: 'Flows', value: data.total_flows },
    { name: 'Plans', value: data.total_plans },
  ] : [];

  return (
    <PanelLayout>
      <div className="flex items-center justify-between mb-6">
        <h1 className="text-2xl font-bold">Admin Dashboard</h1>
        <Link href="/admin/analytics" className="text-sm text-green-600 hover:underline">View Analytics →</Link>
      </div>

      <div className="grid grid-cols-1 md:grid-cols-2 lg:grid-cols-3 gap-4 mb-8">
        {cards.map((card) => (
          <div key={card.label} className="bg-white rounded-xl p-6 shadow-sm border">
            <div className="flex items-center justify-between">
              <div>
                <p className="text-sm text-gray-500">{card.label}</p>
                <p className="text-2xl font-bold mt-1">{card.value}</p>
              </div>
               <div className={`p-3 rounded-lg ${cardBg[card.color]}`}>
                  <card.icon className={cardText[card.color]} size={24} />
              </div>
            </div>
          </div>
        ))}
      </div>

      <div className="grid grid-cols-1 lg:grid-cols-3 gap-6 mb-8">
        <div className="lg:col-span-2">
          <ChartCard title="Platform Overview">
            <ResponsiveContainer width="100%" height={250}>
              <BarChart data={overviewData}>
                <CartesianGrid strokeDasharray="3 3" stroke="#f0f0f0" />
                <XAxis dataKey="name" tick={{ fontSize: 12 }} />
                <YAxis tick={{ fontSize: 12 }} />
                <Tooltip />
                <Bar dataKey="value" fill="#22c55e" radius={[4, 4, 0, 0]} />
              </BarChart>
            </ResponsiveContainer>
          </ChartCard>
        </div>

        <ChartCard title="Revenue" subtitle={`${data?.total_orders || 0} orders placed`}>
          <div className="flex items-center justify-center h-[250px]">
            <div className="text-center">
              <p className="text-4xl font-bold text-green-600">${data?.total_revenue || 0}</p>
              <p className="text-sm text-gray-500 mt-2">Total Revenue</p>
            </div>
          </div>
        </ChartCard>
      </div>

      <div className="grid grid-cols-1 lg:grid-cols-2 gap-6">
        <div className="bg-white rounded-xl p-6 shadow-sm border">
          <h2 className="text-lg font-semibold mb-4">Recent Users</h2>
          <div className="space-y-3">
            {data?.recent_users?.slice(0, 8).map((u: any) => (
              <Link key={u.id} href={`/admin/users/${u.id}`} className="flex items-center gap-3 p-2 hover:bg-gray-50 rounded-lg">
                <div className="w-8 h-8 rounded-full bg-gray-200 flex items-center justify-center text-sm font-medium">
                  {u.name?.[0]?.toUpperCase()}
                </div>
                <div className="flex-1">
                  <p className="text-sm font-medium">{u.name}</p>
                  <p className="text-xs text-gray-500">{u.email}</p>
                </div>
                <StatusBadge status={u.role} />
              </Link>
            ))}
          </div>
        </div>

        <div className="bg-white rounded-xl p-6 shadow-sm border">
          <h2 className="text-lg font-semibold mb-4">Recent Orders</h2>
          <div className="space-y-3">
            {data?.recent_orders?.slice(0, 8).map((o: any) => (
              <div key={o.id} className="flex items-center justify-between p-2 hover:bg-gray-50 rounded-lg">
                <div>
                  <p className="text-sm font-medium">{o.user_name}</p>
                  <p className="text-xs text-gray-500">${o.amount}</p>
                </div>
                <StatusBadge status={o.status} />
              </div>
            ))}
          </div>
        </div>
      </div>
    </PanelLayout>
  );
}
