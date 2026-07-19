'use client';
import PanelLayout from '@/components/layout/PanelLayout';
import { adminAPI } from '@/lib/api';
import { useEffect, useState } from 'react';
import { useParams, useRouter } from 'next/navigation';
import { User } from '@/types';
import { ArrowLeft, Mail, Phone, Calendar, Shield } from 'lucide-react';
import StatusBadge from '@/components/ui/StatusBadge';
import toast from 'react-hot-toast';

export default function AdminUserDetailPage() {
  const params = useParams();
  const router = useRouter();
  const [user, setUser] = useState<User | null>(null);
  const [loading, setLoading] = useState(true);
  const [editing, setEditing] = useState(false);
  const [form, setForm] = useState({ name: '', phone: '' });

  useEffect(() => {
    const id = parseInt(params.id as string);
    if (!id) { router.push('/admin/users'); return; }
    adminAPI.getUser(id).then(({ data }) => {
      setUser(data);
      setForm({ name: data.name, phone: data.phone || '' });
    }).catch(() => {
      toast.error('User not found');
      router.push('/admin/users');
    }).finally(() => setLoading(false));
  }, [params.id, router]);

  const handleSave = async () => {
    if (!user) return;
    try {
      const { data } = await adminAPI.updateUser(user.id, form);
      setUser({ ...user, ...data });
      toast.success('User updated');
      setEditing(false);
    } catch {
      toast.error('Failed to update');
    }
  };

  if (loading) return <PanelLayout><div className="p-8 text-center text-gray-500">Loading...</div></PanelLayout>;
  if (!user) return null;

  return (
    <PanelLayout>
      <button onClick={() => router.push('/admin/users')} className="flex items-center gap-2 text-sm text-gray-500 hover:text-gray-700 mb-4">
        <ArrowLeft size={16} /> Back to Users
      </button>

      <div className="max-w-2xl space-y-6">
        <div className="bg-white rounded-xl border p-6">
          <div className="flex items-center gap-4 mb-6">
            <div className="w-16 h-16 rounded-full bg-green-500 flex items-center justify-center text-white text-2xl font-bold">
              {user.name?.[0]?.toUpperCase()}
            </div>
            <div>
              <h1 className="text-xl font-bold">{user.name}</h1>
              <p className="text-sm text-gray-500">{user.email}</p>
              <div className="flex items-center gap-2 mt-1">
                <StatusBadge status={user.role} />
                <StatusBadge status={user.is_active ? 'Active' : 'Inactive'} />
              </div>
            </div>
          </div>

          <div className="space-y-3 text-sm">
            <div className="flex items-center gap-2 text-gray-600">
              <Mail size={16} /> {user.email}
            </div>
            <div className="flex items-center gap-2 text-gray-600">
              <Phone size={16} /> {user.phone || 'No phone'}
            </div>
            <div className="flex items-center gap-2 text-gray-600">
              <Calendar size={16} /> Joined {user.created_at ? new Date(user.created_at).toLocaleDateString() : 'N/A'}
            </div>
            <div className="flex items-center gap-2 text-gray-600">
              <Shield size={16} /> API Key: <code className="text-xs">{user.api_key?.slice(0, 20)}...</code>
            </div>
          </div>
        </div>

        <div className="bg-white rounded-xl border p-6">
          <div className="flex items-center justify-between mb-4">
            <h2 className="font-semibold">Edit User</h2>
            {!editing && (
              <button onClick={() => setEditing(true)} className="text-sm text-green-600 hover:underline">Edit</button>
            )}
          </div>
          {editing ? (
            <div className="space-y-4">
              <div>
                <label className="block text-sm font-medium mb-1">Name</label>
                <input type="text" value={form.name} onChange={(e) => setForm({ ...form, name: e.target.value })}
                  className="w-full px-4 py-2 border rounded-lg focus:ring-2 focus:ring-green-500 outline-none" />
              </div>
              <div>
                <label className="block text-sm font-medium mb-1">Phone</label>
                <input type="tel" value={form.phone} onChange={(e) => setForm({ ...form, phone: e.target.value })}
                  className="w-full px-4 py-2 border rounded-lg focus:ring-2 focus:ring-green-500 outline-none" />
              </div>
              <div className="flex gap-2">
                <button onClick={() => setEditing(false)} className="px-4 py-2 border rounded-lg hover:bg-gray-50">Cancel</button>
                <button onClick={handleSave} className="px-4 py-2 bg-green-600 text-white rounded-lg hover:bg-green-700">Save</button>
              </div>
            </div>
          ) : (
            <div className="space-y-2 text-sm">
              <div className="flex justify-between py-1 border-b"><span className="text-gray-500">Name</span><span>{user.name}</span></div>
              <div className="flex justify-between py-1 border-b"><span className="text-gray-500">Phone</span><span>{user.phone || '-'}</span></div>
              <div className="flex justify-between py-1 border-b"><span className="text-gray-500">Role</span><span className="capitalize">{user.role}</span></div>
              <div className="flex justify-between py-1"><span className="text-gray-500">Verified</span><span>{user.is_verified ? 'Yes' : 'No'}</span></div>
            </div>
          )}
        </div>
      </div>
    </PanelLayout>
  );
}
