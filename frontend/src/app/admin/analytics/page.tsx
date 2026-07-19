'use client';
import PanelLayout from '@/components/layout/PanelLayout';
import { adminAPI } from '@/lib/api';
import { useEffect, useState } from 'react';
import ChartCard from '@/components/ui/ChartCard';
import { BarChart, Bar, XAxis, YAxis, CartesianGrid, Tooltip, ResponsiveContainer, PieChart, Pie, Cell } from 'recharts';

const COLORS = ['#22c55e', '#3b82f6', '#f59e0b', '#ef4444', '#8b5cf6', '#ec4899'];

export default function AdminAnalyticsPage() {
  const [data, setData] = useState<any>(null);

  useEffect(() => {
    adminAPI.getDashboard().then(({ data }) => setData(data));
  }, []);

  if (!data) return <PanelLayout><div className="p-8 text-center text-gray-500">Loading...</div></PanelLayout>;

  const roleData = [
    { name: 'Admin', value: data.recent_users?.filter((u: any) => u.role === 'admin').length || 0 },
    { name: 'User', value: data.recent_users?.filter((u: any) => u.role === 'user').length || 0 },
    { name: 'Agent', value: data.recent_users?.filter((u: any) => u.role === 'agent').length || 0 },
  ].filter(d => d.value > 0);

  const orderStatusData = [
    { name: 'Completed', value: data.recent_orders?.filter((o: any) => o.status === 'completed').length || 0 },
    { name: 'Pending', value: data.recent_orders?.filter((o: any) => o.status === 'pending').length || 0 },
    { name: 'Failed', value: data.recent_orders?.filter((o: any) => o.status === 'failed').length || 0 },
  ].filter(d => d.value > 0);

  const overviewData = [
    { name: 'Users', value: data.total_users || 0 },
    { name: 'Orders', value: data.total_orders || 0 },
    { name: 'Chats', value: data.total_chats || 0 },
    { name: 'Contacts', value: data.total_contacts || 0 },
    { name: 'Flows', value: data.total_flows || 0 },
  ];

  return (
    <PanelLayout>
      <h1 className="text-2xl font-bold mb-6">Analytics</h1>

      <div className="grid grid-cols-1 lg:grid-cols-2 gap-6">
        <ChartCard title="Platform Overview" subtitle="Total counts across the platform">
          <ResponsiveContainer width="100%" height={300}>
            <BarChart data={overviewData}>
              <CartesianGrid strokeDasharray="3 3" stroke="#f0f0f0" />
              <XAxis dataKey="name" tick={{ fontSize: 12 }} />
              <YAxis tick={{ fontSize: 12 }} />
              <Tooltip />
              <Bar dataKey="value" fill="#22c55e" radius={[4, 4, 0, 0]} />
            </BarChart>
          </ResponsiveContainer>
        </ChartCard>

        {orderStatusData.length > 0 && (
          <ChartCard title="Order Status Distribution">
            <ResponsiveContainer width="100%" height={300}>
              <PieChart>
                <Pie data={orderStatusData} cx="50%" cy="50%" innerRadius={60} outerRadius={100} dataKey="value" label>
                  {orderStatusData.map((_, index) => (
                    <Cell key={index} fill={COLORS[index % COLORS.length]} />
                  ))}
                </Pie>
                <Tooltip />
              </PieChart>
            </ResponsiveContainer>
          </ChartCard>
        )}

        {roleData.length > 0 && (
          <ChartCard title="User Role Breakdown">
            <ResponsiveContainer width="100%" height={300}>
              <PieChart>
                <Pie data={roleData} cx="50%" cy="50%" outerRadius={100} dataKey="value" label>
                  {roleData.map((_, index) => (
                    <Cell key={index} fill={COLORS[index % COLORS.length]} />
                  ))}
                </Pie>
                <Tooltip />
              </PieChart>
            </ResponsiveContainer>
          </ChartCard>
        )}

        <ChartCard title="Revenue" subtitle={`Total: $${data.total_revenue || 0}`}>
          <div className="flex items-center justify-center h-[300px] text-gray-400">
            <div className="text-center">
              <p className="text-4xl font-bold text-green-600">${data.total_revenue || 0}</p>
              <p className="text-sm mt-2">Total Revenue</p>
              <p className="text-xs text-gray-400 mt-1">{data.total_orders} orders placed</p>
            </div>
          </div>
        </ChartCard>
      </div>
    </PanelLayout>
  );
}
