'use client';
import PanelLayout from '@/components/layout/PanelLayout';
import { userAPI } from '@/lib/api';
import { useEffect, useState } from 'react';
import { Flow } from '@/types';
import { Plus, Play, Square, Edit2, Trash2 } from 'lucide-react';
import toast from 'react-hot-toast';
import Link from 'next/link';

export default function FlowsPage() {
  const [flows, setFlows] = useState<Flow[]>([]);
  const [loading, setLoading] = useState(true);

  useEffect(() => {
    userAPI.getFlows().then(({ data }) => setFlows(data)).finally(() => setLoading(false));
  }, []);

  const toggleFlow = async (id: number) => {
    try {
      const { data } = await userAPI.toggleFlow(id);
      setFlows(flows.map(f => f.id === id ? { ...f, is_active: data.is_active } : f));
      toast.success(data.is_active ? 'Flow activated' : 'Flow deactivated');
    } catch {
      toast.error('Failed to toggle flow');
    }
  };

  const deleteFlow = async (id: number) => {
    if (!confirm('Delete this flow?')) return;
    try {
      await userAPI.deleteFlow(id);
      setFlows(flows.filter(f => f.id !== id));
      toast.success('Flow deleted');
    } catch {
      toast.error('Failed to delete flow');
    }
  };

  if (loading) return <PanelLayout><div className="p-8 text-center text-gray-500">Loading...</div></PanelLayout>;

  return (
    <PanelLayout>
      <div className="flex items-center justify-between mb-6">
        <h1 className="text-2xl font-bold">Flow Builder</h1>
        <Link href="/user/flows/new"
          className="flex items-center gap-2 px-4 py-2 bg-green-600 text-white rounded-lg hover:bg-green-700">
          <Plus size={18} /> New Flow
        </Link>
      </div>

      <div className="grid grid-cols-1 md:grid-cols-2 lg:grid-cols-3 gap-4">
        {flows.map((flow) => (
          <div key={flow.id} className="bg-white rounded-xl border p-5 hover:shadow-md transition-shadow">
            <div className="flex items-start justify-between mb-3">
              <div>
                <h3 className="font-semibold">{flow.name}</h3>
                {flow.description && <p className="text-sm text-gray-500 mt-1">{flow.description}</p>}
              </div>
              <span className={`text-xs px-2 py-1 rounded-full capitalize ${
                flow.is_active ? 'bg-green-100 text-green-700' : 'bg-gray-100 text-gray-600'
              }`}>{flow.is_active ? 'Active' : 'Inactive'}</span>
            </div>

            <div className="flex items-center gap-2 text-xs text-gray-500 mb-4">
              <span className="px-2 py-1 bg-gray-100 rounded">Trigger: {flow.trigger}</span>
              <span className="px-2 py-1 bg-gray-100 rounded">{flow.nodes?.length || 0} nodes</span>
            </div>

            <div className="flex items-center gap-2">
              <Link href={`/user/flows/${flow.id}`}
                className="p-2 hover:bg-gray-100 rounded-lg">
                <Edit2 size={16} className="text-blue-600" />
              </Link>
              <button onClick={() => toggleFlow(flow.id)} className="p-2 hover:bg-gray-100 rounded-lg">
                {flow.is_active ? <Square size={16} className="text-yellow-600" /> : <Play size={16} className="text-green-600" />}
              </button>
              <button onClick={() => deleteFlow(flow.id)} className="p-2 hover:bg-red-50 rounded-lg">
                <Trash2 size={16} className="text-red-500" />
              </button>
            </div>
          </div>
        ))}
        {flows.length === 0 && (
          <div className="col-span-full p-12 text-center text-gray-500 border-2 border-dashed rounded-xl">
            <p className="text-lg mb-2">No flows yet</p>
            <p className="text-sm">Create your first automation flow</p>
          </div>
        )}
      </div>
    </PanelLayout>
  );
}
