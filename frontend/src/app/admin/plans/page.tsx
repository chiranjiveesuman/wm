'use client';
import PanelLayout from '@/components/layout/PanelLayout';
import { adminAPI } from '@/lib/api';
import { useEffect, useState } from 'react';
import { Plan } from '@/types';
import { Plus, Edit2, Trash2, Check } from 'lucide-react';
import toast from 'react-hot-toast';

export default function AdminPlansPage() {
  const [plans, setPlans] = useState<Plan[]>([]);
  const [showModal, setShowModal] = useState(false);
  const [editId, setEditId] = useState<number | null>(null);
  const [form, setForm] = useState<any>({
    name: '', description: '', price: 0, duration_days: 30,
    max_contacts: 100, max_chats: 50, max_flows: 5, max_campaigns: 5,
    max_agents: 0, max_templates: 10, max_broadcast_per_month: 100
  });

  useEffect(() => {
    adminAPI.getPlans().then(({ data }) => setPlans(data));
  }, []);

  const openCreate = () => {
    setEditId(null);
    setForm({ name: '', description: '', price: 0, duration_days: 30, max_contacts: 100, max_chats: 50, max_flows: 5, max_campaigns: 5, max_agents: 0, max_templates: 10, max_broadcast_per_month: 100 });
    setShowModal(true);
  };

  const openEdit = (p: Plan) => {
    setEditId(p.id);
    setForm({ name: p.name, description: p.description || '', price: p.price, duration_days: p.duration_days, max_contacts: p.max_contacts, max_chats: p.max_chats, max_flows: p.max_flows, max_campaigns: p.max_campaigns, max_agents: p.max_agents, max_templates: p.max_templates, max_broadcast_per_month: p.max_broadcast_per_month });
    setShowModal(true);
  };

  const handleSubmit = async (e: React.FormEvent) => {
    e.preventDefault();
    try {
      if (editId) {
        await adminAPI.updatePlan(editId, form);
        setPlans(plans.map(p => p.id === editId ? { ...p, ...form } : p));
        toast.success('Plan updated');
      } else {
        const { data } = await adminAPI.createPlan(form);
        setPlans([...plans, data]);
        toast.success('Plan created');
      }
      setShowModal(false);
    } catch (err: any) {
      toast.error(err.response?.data?.detail || 'Failed');
    }
  };

  const handleDelete = async (id: number) => {
    if (!confirm('Delete this plan?')) return;
    try {
      await adminAPI.deletePlan(id);
      setPlans(plans.filter(p => p.id !== id));
      toast.success('Plan deleted');
    } catch { toast.error('Failed'); }
  };

  return (
    <PanelLayout>
      <div className="flex items-center justify-between mb-6">
        <h1 className="text-2xl font-bold">Subscription Plans</h1>
        <button onClick={openCreate}
          className="flex items-center gap-2 px-4 py-2 bg-green-600 text-white rounded-lg hover:bg-green-700">
          <Plus size={18} /> New Plan
        </button>
      </div>

      <div className="grid grid-cols-1 md:grid-cols-2 lg:grid-cols-3 gap-4">
        {plans.map((p) => (
          <div key={p.id} className="bg-white rounded-xl border p-6">
            <h3 className="text-lg font-bold">{p.name}</h3>
            <p className="text-3xl font-bold mt-2">${p.price}<span className="text-sm font-normal text-gray-500">/{p.duration_days}d</span></p>
            <p className="text-sm text-gray-500 mt-1">{p.description}</p>
            <div className="mt-4 space-y-2">
              {p.max_contacts && <p className="text-sm flex items-center gap-2"><Check size={14} className="text-green-600" />{p.max_contacts} Contacts</p>}
              {p.max_chats && <p className="text-sm flex items-center gap-2"><Check size={14} className="text-green-600" />{p.max_chats} Chats</p>}
              {p.max_flows && <p className="text-sm flex items-center gap-2"><Check size={14} className="text-green-600" />{p.max_flows} Flows</p>}
              {p.max_agents && <p className="text-sm flex items-center gap-2"><Check size={14} className="text-green-600" />{p.max_agents} Agents</p>}
            </div>
            <div className="flex items-center gap-2 mt-4 pt-4 border-t">
              <button onClick={() => openEdit(p)} className="p-2 hover:bg-gray-100 rounded-lg"><Edit2 size={16} /></button>
              <button onClick={() => handleDelete(p.id)} className="p-2 hover:bg-red-50 rounded-lg"><Trash2 size={16} className="text-red-500" /></button>
            </div>
          </div>
        ))}
      </div>

      {showModal && (
        <div className="fixed inset-0 bg-black/50 z-50 flex items-center justify-center p-4 overflow-y-auto">
          <div className="bg-white rounded-xl w-full max-w-lg p-6 my-8">
            <h2 className="text-lg font-bold mb-4">{editId ? 'Edit Plan' : 'New Plan'}</h2>
            <form onSubmit={handleSubmit} className="space-y-3">
              <input type="text" placeholder="Plan Name" required value={form.name}
                onChange={e => setForm({ ...form, name: e.target.value })}
                className="w-full px-4 py-2 border rounded-lg focus:ring-2 focus:ring-green-500 outline-none" />
              <textarea placeholder="Description" value={form.description} rows={2}
                onChange={e => setForm({ ...form, description: e.target.value })}
                className="w-full px-4 py-2 border rounded-lg focus:ring-2 focus:ring-green-500 outline-none" />
              <div className="grid grid-cols-2 gap-3">
                <input type="number" placeholder="Price" required value={form.price}
                  onChange={e => setForm({ ...form, price: parseFloat(e.target.value) || 0 })}
                  className="w-full px-4 py-2 border rounded-lg focus:ring-2 focus:ring-green-500 outline-none" />
                <input type="number" placeholder="Duration (days)" required value={form.duration_days}
                  onChange={e => setForm({ ...form, duration_days: parseInt(e.target.value) || 30 })}
                  className="w-full px-4 py-2 border rounded-lg focus:ring-2 focus:ring-green-500 outline-none" />
              </div>
              <div className="grid grid-cols-2 gap-3">
                <input type="number" placeholder="Max Contacts" value={form.max_contacts}
                  onChange={e => setForm({ ...form, max_contacts: parseInt(e.target.value) || 0 })}
                  className="w-full px-4 py-2 border rounded-lg focus:ring-2 focus:ring-green-500 outline-none" />
                <input type="number" placeholder="Max Chats" value={form.max_chats}
                  onChange={e => setForm({ ...form, max_chats: parseInt(e.target.value) || 0 })}
                  className="w-full px-4 py-2 border rounded-lg focus:ring-2 focus:ring-green-500 outline-none" />
                <input type="number" placeholder="Max Flows" value={form.max_flows}
                  onChange={e => setForm({ ...form, max_flows: parseInt(e.target.value) || 0 })}
                  className="w-full px-4 py-2 border rounded-lg" />
                <input type="number" placeholder="Max Agents" value={form.max_agents}
                  onChange={e => setForm({ ...form, max_agents: parseInt(e.target.value) || 0 })}
                  className="w-full px-4 py-2 border rounded-lg" />
              </div>
              <div className="flex gap-2 justify-end pt-2">
                <button type="button" onClick={() => setShowModal(false)}
                  className="px-4 py-2 border rounded-lg hover:bg-gray-50">Cancel</button>
                <button type="submit" className="px-4 py-2 bg-green-600 text-white rounded-lg hover:bg-green-700">
                  {editId ? 'Update' : 'Create'}
                </button>
              </div>
            </form>
          </div>
        </div>
      )}
    </PanelLayout>
  );
}
