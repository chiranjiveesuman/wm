'use client';
import PanelLayout from '@/components/layout/PanelLayout';
import { userAPI } from '@/lib/api';
import { useEffect, useState } from 'react';
import { Template } from '@/types';
import { Plus, Edit2, Trash2, FileText } from 'lucide-react';
import toast from 'react-hot-toast';

export default function TemplatesPage() {
  const [templates, setTemplates] = useState<Template[]>([]);
  const [showModal, setShowModal] = useState(false);
  const [editId, setEditId] = useState<number | null>(null);
  const [form, setForm] = useState({ name: '', category: 'marketing', language: 'en', body_content: '', footer_content: '' });

  useEffect(() => {
    userAPI.getTemplates().then(({ data }) => setTemplates(data));
  }, []);

  const openCreate = () => {
    setEditId(null);
    setForm({ name: '', category: 'marketing', language: 'en', body_content: '', footer_content: '' });
    setShowModal(true);
  };

  const openEdit = (t: Template) => {
    setEditId(t.id);
    setForm({ name: t.name, category: t.category, language: t.language, body_content: t.body_content, footer_content: t.footer_content || '' });
    setShowModal(true);
  };

  const handleSubmit = async (e: React.FormEvent) => {
    e.preventDefault();
    try {
      if (editId) {
        await userAPI.updateTemplate(editId, form);
        setTemplates(templates.map(t => t.id === editId ? { ...t, ...form } : t));
        toast.success('Template updated');
      } else {
        const { data } = await userAPI.createTemplate(form);
        setTemplates([data, ...templates]);
        toast.success('Template created');
      }
      setShowModal(false);
      setForm({ name: '', category: 'marketing', language: 'en', body_content: '', footer_content: '' });
    } catch (err: any) {
      toast.error(err.response?.data?.detail || 'Failed to save template');
    }
  };

  const handleDelete = async (id: number) => {
    if (!confirm('Delete this template?')) return;
    try {
      await userAPI.deleteTemplate(id);
      setTemplates(templates.filter(t => t.id !== id));
      toast.success('Template deleted');
    } catch {
      toast.error('Failed to delete template');
    }
  };

  return (
    <PanelLayout>
      <div className="flex items-center justify-between mb-6">
        <h1 className="text-2xl font-bold">Message Templates</h1>
        <button onClick={openCreate}
          className="flex items-center gap-2 px-4 py-2 bg-green-600 text-white rounded-lg hover:bg-green-700">
          <Plus size={18} /> New Template
        </button>
      </div>

      <div className="grid grid-cols-1 md:grid-cols-2 lg:grid-cols-3 gap-4">
        {templates.map((t) => (
          <div key={t.id} className="bg-white rounded-xl border p-5">
            <div className="flex items-start justify-between mb-3">
              <div className="flex items-center gap-2">
                <FileText size={20} className="text-green-600" />
                <div>
                  <h3 className="font-semibold">{t.name}</h3>
                  <p className="text-xs text-gray-500">{t.category} · {t.language}</p>
                </div>
              </div>
              <span className={`text-xs px-2 py-1 rounded-full ${
                t.status === 'approved' ? 'bg-green-100 text-green-700' :
                t.status === 'rejected' ? 'bg-red-100 text-red-700' : 'bg-yellow-100 text-yellow-700'
              }`}>{t.status}</span>
            </div>
            <div className="bg-gray-50 rounded-lg p-3 mb-3">
              <p className="text-sm text-gray-700">{t.body_content}</p>
            </div>
            <div className="flex items-center justify-between">
              <span className="text-xs text-gray-400">{t.id ? `ID: ${t.id}` : ''}</span>
              <div className="flex items-center gap-1">
                <button onClick={() => openEdit(t)} className="p-1.5 hover:bg-gray-100 rounded">
                  <Edit2 size={14} className="text-gray-500" />
                </button>
                <button onClick={() => handleDelete(t.id)} className="p-1.5 hover:bg-red-50 rounded">
                  <Trash2 size={14} className="text-red-500" />
                </button>
              </div>
            </div>
          </div>
        ))}
      </div>

      {showModal && (
        <div className="fixed inset-0 bg-black/50 z-50 flex items-center justify-center p-4">
          <div className="bg-white rounded-xl w-full max-w-lg p-6">
            <h2 className="text-lg font-bold mb-4">{editId ? 'Edit Template' : 'New Template'}</h2>
            <form onSubmit={handleSubmit} className="space-y-4">
              <input type="text" placeholder="Template Name" required value={form.name}
                onChange={(e) => setForm({ ...form, name: e.target.value })}
                className="w-full px-4 py-2 border rounded-lg focus:ring-2 focus:ring-green-500 outline-none" />
              <select value={form.category} onChange={(e) => setForm({ ...form, category: e.target.value })}
                className="w-full px-4 py-2 border rounded-lg focus:ring-2 focus:ring-green-500 outline-none">
                <option value="marketing">Marketing</option>
                <option value="utility">Utility</option>
                <option value="authentication">Authentication</option>
              </select>
              <textarea placeholder="Body Content *" required rows={4} value={form.body_content}
                onChange={(e) => setForm({ ...form, body_content: e.target.value })}
                className="w-full px-4 py-2 border rounded-lg focus:ring-2 focus:ring-green-500 outline-none" />
              <input type="text" placeholder="Footer (optional)" value={form.footer_content}
                onChange={(e) => setForm({ ...form, footer_content: e.target.value })}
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
