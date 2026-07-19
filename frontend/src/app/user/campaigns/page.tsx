'use client';
import PanelLayout from '@/components/layout/PanelLayout';
import { userAPI } from '@/lib/api';
import { useEffect, useState } from 'react';
import { Campaign } from '@/types';
import { Plus, Edit2, Send, Trash2, BarChart3 } from 'lucide-react';
import toast from 'react-hot-toast';

export default function CampaignsPage() {
  const [campaigns, setCampaigns] = useState<Campaign[]>([]);
  const [showModal, setShowModal] = useState(false);
  const [editId, setEditId] = useState<number | null>(null);
  const [form, setForm] = useState({ name: '', template_id: '' });

  useEffect(() => {
    userAPI.getCampaigns().then(({ data }) => setCampaigns(data));
  }, []);

  const openCreate = () => {
    setEditId(null);
    setForm({ name: '', template_id: '' });
    setShowModal(true);
  };

  const openEdit = (c: Campaign) => {
    setEditId(c.id);
    setForm({ name: c.name, template_id: c.template_id?.toString() || '' });
    setShowModal(true);
  };

  const handleSubmit = async (e: React.FormEvent) => {
    e.preventDefault();
    try {
      const payload = { ...form, template_id: form.template_id ? parseInt(form.template_id) : undefined };
      if (editId) {
        await userAPI.updateCampaign(editId, payload);
        setCampaigns(campaigns.map(c => c.id === editId ? { ...c, ...payload } : c));
        toast.success('Campaign updated');
      } else {
        const { data } = await userAPI.createCampaign(payload);
        setCampaigns([data, ...campaigns]);
        toast.success('Campaign created');
      }
      setShowModal(false);
      setForm({ name: '', template_id: '' });
    } catch (err: any) {
      toast.error(err.response?.data?.detail || 'Failed');
    }
  };

  const handleSend = async (id: number) => {
    try {
      await userAPI.sendCampaign(id);
      setCampaigns(campaigns.map(c => c.id === id ? { ...c, status: 'sending' } : c));
      toast.success('Campaign started');
    } catch {
      toast.error('Failed to send campaign');
    }
  };

  const handleDelete = async (id: number) => {
    if (!confirm('Delete this campaign?')) return;
    try {
      await userAPI.deleteCampaign(id);
      setCampaigns(campaigns.filter(c => c.id !== id));
      toast.success('Campaign deleted');
    } catch { toast.error('Failed'); }
  };

  return (
    <PanelLayout>
      <div className="flex items-center justify-between mb-6">
        <h1 className="text-2xl font-bold">Campaigns</h1>
        <button onClick={openCreate}
          className="flex items-center gap-2 px-4 py-2 bg-green-600 text-white rounded-lg hover:bg-green-700">
          <Plus size={18} /> New Campaign
        </button>
      </div>

      <div className="grid grid-cols-1 gap-4">
        {campaigns.map((c) => (
          <div key={c.id} className="bg-white rounded-xl border p-5">
            <div className="flex items-center justify-between">
              <div className="flex items-center gap-3">
                <BarChart3 className="text-green-600" size={24} />
                <div>
                  <h3 className="font-semibold">{c.name}</h3>
                  <p className="text-xs text-gray-500">
                    Sent: {c.sent_count} / Failed: {c.failed_count} / Total: {c.total_contacts}
                  </p>
                </div>
              </div>
              <div className="flex items-center gap-3">
                <span className={`text-xs px-2 py-1 rounded-full capitalize ${
                  c.status === 'completed' ? 'bg-green-100 text-green-700' :
                  c.status === 'sending' ? 'bg-blue-100 text-blue-700' :
                  c.status === 'draft' ? 'bg-gray-100 text-gray-600' : 'bg-yellow-100 text-yellow-700'
                }`}>{c.status}</span>
                {c.status === 'draft' && (
                  <button onClick={() => handleSend(c.id)}
                    className="p-2 hover:bg-green-50 rounded-lg"><Send size={16} className="text-green-600" /></button>
                )}
                <button onClick={() => openEdit(c)}
                  className="p-2 hover:bg-blue-50 rounded-lg"><Edit2 size={16} className="text-blue-500" /></button>
                <button onClick={() => handleDelete(c.id)}
                  className="p-2 hover:bg-red-50 rounded-lg"><Trash2 size={16} className="text-red-500" /></button>
              </div>
            </div>
          </div>
        ))}
        {campaigns.length === 0 && (
          <div className="p-12 text-center text-gray-500 border-2 border-dashed rounded-xl">
            <p>No campaigns yet</p>
          </div>
        )}
      </div>

      {showModal && (
        <div className="fixed inset-0 bg-black/50 z-50 flex items-center justify-center p-4">
          <div className="bg-white rounded-xl w-full max-w-md p-6">
            <h2 className="text-lg font-bold mb-4">{editId ? 'Edit Campaign' : 'New Campaign'}</h2>
            <form onSubmit={handleSubmit} className="space-y-4">
              <input type="text" placeholder="Campaign Name" required value={form.name}
                onChange={(e) => setForm({ ...form, name: e.target.value })}
                className="w-full px-4 py-2 border rounded-lg focus:ring-2 focus:ring-green-500 outline-none" />
              <input type="number" placeholder="Template ID (optional)" value={form.template_id}
                onChange={(e) => setForm({ ...form, template_id: e.target.value })}
                className="w-full px-4 py-2 border rounded-lg focus:ring-2 focus:ring-green-500 outline-none" />
              <div className="flex gap-2 justify-end">
                <button type="button" onClick={() => setShowModal(false)}
                  className="px-4 py-2 border rounded-lg hover:bg-gray-50">Cancel</button>
                <button type="submit" className="px-4 py-2 bg-green-600 text-white rounded-lg hover:bg-green-700">
                  Create</button>
              </div>
            </form>
          </div>
        </div>
      )}
    </PanelLayout>
  );
}
