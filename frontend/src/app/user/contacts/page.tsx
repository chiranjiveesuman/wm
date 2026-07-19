'use client';
import PanelLayout from '@/components/layout/PanelLayout';
import { userAPI } from '@/lib/api';
import { useEffect, useState } from 'react';
import { Contact } from '@/types';
import { Plus, Search, Edit2, Trash2, Phone, Mail } from 'lucide-react';
import toast from 'react-hot-toast';

export default function ContactsPage() {
  const [contacts, setContacts] = useState<Contact[]>([]);
  const [search, setSearch] = useState('');
  const [showModal, setShowModal] = useState(false);
  const [editContact, setEditContact] = useState<Contact | null>(null);
  const [form, setForm] = useState({ name: '', phone: '', email: '', notes: '' });

  useEffect(() => {
    userAPI.getContacts({ limit: 100 }).then(({ data }) => setContacts(data));
  }, []);

  const openCreate = () => {
    setEditContact(null);
    setForm({ name: '', phone: '', email: '', notes: '' });
    setShowModal(true);
  };

  const openEdit = (c: Contact) => {
    setEditContact(c);
    setForm({ name: c.name || '', phone: c.phone, email: c.email || '', notes: c.notes || '' });
    setShowModal(true);
  };

  const handleSubmit = async (e: React.FormEvent) => {
    e.preventDefault();
    try {
      if (editContact) {
        await userAPI.updateContact(editContact.id, form);
        setContacts(contacts.map(c => c.id === editContact.id ? { ...c, ...form } : c));
        toast.success('Contact updated');
      } else {
        const { data } = await userAPI.createContact(form);
        setContacts([data, ...contacts]);
        toast.success('Contact created');
      }
      setShowModal(false);
    } catch (err: any) {
      toast.error(err.response?.data?.detail || 'Failed to save contact');
    }
  };

  const handleDelete = async (id: number) => {
    if (!confirm('Delete this contact?')) return;
    try {
      await userAPI.deleteContact(id);
      setContacts(contacts.filter(c => c.id !== id));
      toast.success('Contact deleted');
    } catch {
      toast.error('Failed to delete contact');
    }
  };

  const filtered = contacts.filter(c =>
    c.name?.toLowerCase().includes(search.toLowerCase()) ||
    c.phone.includes(search) ||
    c.email?.toLowerCase().includes(search.toLowerCase())
  );

  return (
    <PanelLayout>
      <div className="flex items-center justify-between mb-6">
        <h1 className="text-2xl font-bold">Contacts</h1>
        <button onClick={openCreate}
          className="flex items-center gap-2 px-4 py-2 bg-green-600 text-white rounded-lg hover:bg-green-700">
          <Plus size={18} /> Add Contact
        </button>
      </div>

      <div className="bg-white rounded-xl border">
        <div className="p-4 border-b">
          <div className="relative max-w-md">
            <Search size={16} className="absolute left-3 top-1/2 -translate-y-1/2 text-gray-400" />
            <input type="text" placeholder="Search contacts..." value={search}
              onChange={(e) => setSearch(e.target.value)}
              className="w-full pl-9 pr-3 py-2 border rounded-lg text-sm focus:ring-2 focus:ring-green-500 outline-none" />
          </div>
        </div>
        <div className="divide-y">
          {filtered.map((c) => (
            <div key={c.id} className="p-4 flex items-center justify-between hover:bg-gray-50">
              <div className="flex items-center gap-3">
                <div className="w-10 h-10 rounded-full bg-green-100 flex items-center justify-center text-green-700 font-medium">
                  {c.name?.[0]?.toUpperCase() || '?'}
                </div>
                <div>
                  <p className="font-medium">{c.name || 'Unnamed'}</p>
                  <div className="flex items-center gap-3 text-sm text-gray-500">
                    <span className="flex items-center gap-1"><Phone size={12} />{c.phone}</span>
                    {c.email && <span className="flex items-center gap-1"><Mail size={12} />{c.email}</span>}
                  </div>
                </div>
              </div>
              <div className="flex items-center gap-2">
                {c.tags?.map((t, i) => (
                  <span key={i} className="text-xs px-2 py-1 bg-gray-100 rounded-full">{t}</span>
                ))}
                <button onClick={() => openEdit(c)} className="p-2 hover:bg-gray-100 rounded-lg">
                  <Edit2 size={16} className="text-gray-500" />
                </button>
                <button onClick={() => handleDelete(c.id)} className="p-2 hover:bg-red-50 rounded-lg">
                  <Trash2 size={16} className="text-red-500" />
                </button>
              </div>
            </div>
          ))}
          {filtered.length === 0 && (
            <div className="p-8 text-center text-gray-500">No contacts found</div>
          )}
        </div>
      </div>

      {showModal && (
        <div className="fixed inset-0 bg-black/50 z-50 flex items-center justify-center p-4">
          <div className="bg-white rounded-xl w-full max-w-md p-6">
            <h2 className="text-lg font-bold mb-4">{editContact ? 'Edit Contact' : 'New Contact'}</h2>
            <form onSubmit={handleSubmit} className="space-y-4">
              <input type="text" placeholder="Name" value={form.name}
                onChange={(e) => setForm({ ...form, name: e.target.value })}
                className="w-full px-4 py-2 border rounded-lg focus:ring-2 focus:ring-green-500 outline-none" />
              <input type="tel" placeholder="Phone *" required value={form.phone}
                onChange={(e) => setForm({ ...form, phone: e.target.value })}
                className="w-full px-4 py-2 border rounded-lg focus:ring-2 focus:ring-green-500 outline-none" />
              <input type="email" placeholder="Email" value={form.email}
                onChange={(e) => setForm({ ...form, email: e.target.value })}
                className="w-full px-4 py-2 border rounded-lg focus:ring-2 focus:ring-green-500 outline-none" />
              <textarea placeholder="Notes" value={form.notes} rows={3}
                onChange={(e) => setForm({ ...form, notes: e.target.value })}
                className="w-full px-4 py-2 border rounded-lg focus:ring-2 focus:ring-green-500 outline-none" />
              <div className="flex gap-2 justify-end">
                <button type="button" onClick={() => setShowModal(false)}
                  className="px-4 py-2 border rounded-lg hover:bg-gray-50">Cancel</button>
                <button type="submit"
                  className="px-4 py-2 bg-green-600 text-white rounded-lg hover:bg-green-700">
                  {editContact ? 'Update' : 'Create'}
                </button>
              </div>
            </form>
          </div>
        </div>
      )}
    </PanelLayout>
  );
}
