'use client';
import PanelLayout from '@/components/layout/PanelLayout';
import { userAPI } from '@/lib/api';
import { useEffect, useState } from 'react';
import { Webhook } from '@/types';
import { Plus, Edit2, Trash2, Power, PowerOff, Webhook as WebhookIcon } from 'lucide-react';
import toast from 'react-hot-toast';

export default function WebhooksPage() {
  const [webhooks, setWebhooks] = useState<Webhook[]>([]);
  const [showModal, setShowModal] = useState(false);
  const [editId, setEditId] = useState<number | null>(null);
  const [form, setForm] = useState({ name: '', url: '', events: '' });

  useEffect(() => {
    userAPI.getWebhooks().then(({ data }) => setWebhooks(data));
  }, []);

  const openCreate = () => {
    setEditId(null);
    setForm({ name: '', url: '', events: '' });
    setShowModal(true);
  };

  const openEdit = (w: Webhook) => {
    setEditId(w.id);
    setForm({ name: w.name, url: w.url, events: (w.events || []).join(', ') });
    setShowModal(true);
  };

  const handleSubmit = async (e: React.FormEvent) => {
    e.preventDefault();
    try {
      const payload = { ...form, events: form.events.split(',').map((e: string) => e.trim()).filter(Boolean) };
      if (editId) {
        await userAPI.updateWebhook(editId, payload);
        setWebhooks(webhooks.map(w => w.id === editId ? { ...w, ...payload } : w));
        toast.success('Webhook updated');
      } else {
        const { data } = await userAPI.createWebhook(payload);
        setWebhooks([...webhooks, data]);
        toast.success('Webhook created');
      }
      setShowModal(false);
      setForm({ name: '', url: '', events: '' });
    } catch (err: any) {
      toast.error(err.response?.data?.detail || 'Failed');
    }
  };

  const handleToggle = async (id: number) => {
    try {
      const { data } = await userAPI.toggleWebhook(id);
      setWebhooks(webhooks.map(w => w.id === id ? { ...w, is_active: data.is_active } : w));
      toast.success(data.is_active ? 'Webhook activated' : 'Webhook deactivated');
    } catch { toast.error('Failed to toggle'); }
  };

  const handleDelete = async (id: number) => {
    if (!confirm('Delete this webhook?')) return;
    try {
      await userAPI.deleteWebhook(id);
      setWebhooks(webhooks.filter(w => w.id !== id));
      toast.success('Webhook deleted');
    } catch { toast.error('Failed'); }
  };

  return (
    <PanelLayout>
      <div className="flex items-center justify-between mb-6">
        <h1 className="text-2xl font-bold">Webhooks</h1>
        <button onClick={openCreate}
          className="flex items-center gap-2 px-4 py-2 bg-green-600 text-white rounded-lg hover:bg-green-700">
          <Plus size={18} /> New Webhook
        </button>
      </div>

      <div className="space-y-3">
        {webhooks.map((w) => (
          <div key={w.id} className="bg-white rounded-xl border p-5 flex items-center justify-between">
            <div className="flex items-center gap-3">
              <WebhookIcon size={24} className="text-green-600" />
              <div>
                <h3 className="font-semibold">{w.name}</h3>
                <p className="text-sm text-gray-500">{w.url}</p>
                {w.events && <p className="text-xs text-gray-400 mt-1">Events: {w.events.join(', ')}</p>}
              </div>
            </div>
            <div className="flex items-center gap-2">
              <button onClick={() => handleToggle(w.id)} className="p-2 hover:bg-gray-100 rounded-lg"
                title={w.is_active ? 'Deactivate' : 'Activate'}>
                {w.is_active ? <Power size={16} className="text-green-600" /> : <PowerOff size={16} className="text-gray-400" />}
              </button>
              <button onClick={() => openEdit(w)} className="p-2 hover:bg-blue-50 rounded-lg">
                <Edit2 size={16} className="text-blue-500" />
              </button>
              <button onClick={() => handleDelete(w.id)} className="p-2 hover:bg-red-50 rounded-lg">
                <Trash2 size={16} className="text-red-500" />
              </button>
            </div>
          </div>
        ))}
        {webhooks.length === 0 && (
          <div className="p-12 text-center text-gray-500 border-2 border-dashed rounded-xl">
            <p>No webhooks configured</p>
          </div>
        )}
      </div>

      {showModal && (
        <div className="fixed inset-0 bg-black/50 z-50 flex items-center justify-center p-4">
          <div className="bg-white rounded-xl w-full max-w-md p-6">
            <h2 className="text-lg font-bold mb-4">{editId ? 'Edit Webhook' : 'New Webhook'}</h2>
            <form onSubmit={handleSubmit} className="space-y-4">
              <input type="text" placeholder="Webhook Name" required value={form.name}
                onChange={e => setForm({ ...form, name: e.target.value })}
                className="w-full px-4 py-2 border rounded-lg focus:ring-2 focus:ring-green-500 outline-none" />
              <input type="url" placeholder="Endpoint URL" required value={form.url}
                onChange={e => setForm({ ...form, url: e.target.value })}
                className="w-full px-4 py-2 border rounded-lg focus:ring-2 focus:ring-green-500 outline-none" />
              <input type="text" placeholder="Events (comma-separated)" value={form.events}
                onChange={e => setForm({ ...form, events: e.target.value })}
                className="w-full px-4 py-2 border rounded-lg focus:ring-2 focus:ring-green-500 outline-none" />
              <div className="flex gap-2 justify-end">
                <button type="button" onClick={() => setShowModal(false)}
                  className="px-4 py-2 border rounded-lg hover:bg-gray-50">Cancel</button>
                <button type="submit" className="px-4 py-2 bg-green-600 text-white rounded-lg hover:bg-green-700">Create</button>
              </div>
            </form>
          </div>
        </div>
      )}
    </PanelLayout>
  );
}
