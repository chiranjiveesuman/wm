'use client';
import PanelLayout from '@/components/layout/PanelLayout';
import { adminAPI } from '@/lib/api';
import { useEffect, useState } from 'react';
import { ShoppingCart, Search } from 'lucide-react';

export default function AdminOrdersPage() {
  const [orders, setOrders] = useState<any[]>([]);
  const [search, setSearch] = useState('');

  useEffect(() => {
    adminAPI.getOrders({ limit: 100 }).then(({ data }) => setOrders(data.items || []));
  }, []);

  return (
    <PanelLayout>
      <h1 className="text-2xl font-bold mb-6">Orders</h1>
      <div className="bg-white rounded-xl border">
        <div className="p-4 border-b">
          <div className="relative max-w-md">
            <Search size={16} className="absolute left-3 top-1/2 -translate-y-1/2 text-gray-400" />
            <input type="text" placeholder="Search orders..." value={search}
              onChange={(e) => setSearch(e.target.value)}
              className="w-full pl-9 pr-3 py-2 border rounded-lg text-sm focus:ring-2 focus:ring-green-500 outline-none" />
          </div>
        </div>
        <div className="divide-y">
          {orders.filter(o => !search || o.user_name?.toLowerCase().includes(search.toLowerCase())).map((o) => (
            <div key={o.id} className="p-4 flex items-center justify-between hover:bg-gray-50">
              <div className="flex items-center gap-3">
                <ShoppingCart size={20} className="text-gray-400" />
                <div>
                  <p className="font-medium">{o.user_name}</p>
                  <p className="text-sm text-gray-500">{o.user_email} · {o.plan_name}</p>
                </div>
              </div>
              <div className="flex items-center gap-3">
                <span className="font-medium">${o.amount}</span>
                <span className={`text-xs px-2 py-1 rounded-full capitalize ${
                  o.status === 'completed' ? 'bg-green-100 text-green-700' :
                  o.status === 'failed' ? 'bg-red-100 text-red-700' : 'bg-yellow-100 text-yellow-700'
                }`}>{o.status}</span>
                <span className="text-xs text-gray-400">{o.payment_method || 'N/A'}</span>
              </div>
            </div>
          ))}
        </div>
      </div>
    </PanelLayout>
  );
}
