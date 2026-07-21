'use client';
import PanelLayout from '@/components/layout/PanelLayout';
import { useAuthStore } from '@/store/auth';
import { authAPI } from '@/lib/api';
import { useEffect, useState } from 'react';
import toast from 'react-hot-toast';
import { Save, Shield, Mail } from 'lucide-react';

export default function UserSettingsPage() {
  const { user, setAuth } = useAuthStore();
  const [form, setForm] = useState({
    name: user?.name || '',
    phone: user?.phone || '',
  });
  const [saving, setSaving] = useState(false);

  // 2FA state
  const [twofaEnabled, setTwofaEnabled] = useState(!!user?.is_2fa_enabled);
  const [setup, setSetup] = useState<{ secret: string; qr_code: string } | null>(null);
  const [code, setCode] = useState('');
  const [twofaBusy, setTwofaBusy] = useState(false);

  useEffect(() => {
    authAPI.twofaStatus()
      .then(({ data }) => setTwofaEnabled(!!data.is_2fa_enabled))
      .catch(() => {});
  }, []);

  const handleSubmit = async (e: React.FormEvent) => {
    e.preventDefault();
    setSaving(true);
    try {
      const { data } = await authAPI.updateMe(form);
      const token = localStorage.getItem('token');
      if (token) setAuth(data, token);
      toast.success('Profile updated');
    } catch (err: any) {
      toast.error(err.response?.data?.detail || 'Failed to update');
    } finally {
      setSaving(false);
    }
  };

  const start2faSetup = async () => {
    setTwofaBusy(true);
    try {
      const { data } = await authAPI.setup2fa();
      setSetup({ secret: data.secret, qr_code: data.qr_code });
      setCode('');
    } catch (err: any) {
      toast.error(err.response?.data?.detail || 'Could not start 2FA setup');
    } finally {
      setTwofaBusy(false);
    }
  };

  const enable2fa = async () => {
    setTwofaBusy(true);
    try {
      await authAPI.enable2fa(code);
      setTwofaEnabled(true);
      setSetup(null);
      setCode('');
      toast.success('2FA enabled');
      if (user) {
        const token = localStorage.getItem('token');
        if (token) setAuth({ ...user, is_2fa_enabled: true }, token);
      }
    } catch (err: any) {
      toast.error(err.response?.data?.detail || 'Invalid code');
    } finally {
      setTwofaBusy(false);
    }
  };

  const disable2fa = async () => {
    setTwofaBusy(true);
    try {
      await authAPI.disable2fa(code);
      setTwofaEnabled(false);
      setCode('');
      toast.success('2FA disabled');
      if (user) {
        const token = localStorage.getItem('token');
        if (token) setAuth({ ...user, is_2fa_enabled: false }, token);
      }
    } catch (err: any) {
      toast.error(err.response?.data?.detail || 'Invalid code');
    } finally {
      setTwofaBusy(false);
    }
  };

  const resendVerification = async () => {
    try {
      await authAPI.sendVerification();
      toast.success('Verification email sent');
    } catch (err: any) {
      toast.error(err.response?.data?.detail || 'Could not send verification');
    }
  };

  return (
    <PanelLayout>
      <h1 className="text-2xl font-bold mb-6">Profile Settings</h1>

      <div className="max-w-lg space-y-6">
        <div className="bg-white rounded-xl border p-6">
          <div className="flex items-center gap-3 mb-6">
            <div className="w-14 h-14 rounded-full bg-green-500 flex items-center justify-center text-white text-xl font-bold">
              {user?.name?.[0]?.toUpperCase()}
            </div>
            <div>
              <p className="font-medium text-lg">{user?.name}</p>
              <p className="text-sm text-gray-500">{user?.email}</p>
              <span className="text-xs px-2 py-0.5 rounded-full bg-green-100 text-green-700 capitalize">{user?.role}</span>
            </div>
          </div>

          <form onSubmit={handleSubmit} className="space-y-4">
            <div>
              <label className="block text-sm font-medium text-gray-700 mb-1">Full Name</label>
              <input type="text" required value={form.name}
                onChange={(e) => setForm({ ...form, name: e.target.value })}
                className="w-full px-4 py-2 border rounded-lg focus:ring-2 focus:ring-green-500 outline-none" />
            </div>
            <div>
              <label className="block text-sm font-medium text-gray-700 mb-1">Phone</label>
              <input type="tel" value={form.phone}
                onChange={(e) => setForm({ ...form, phone: e.target.value })}
                className="w-full px-4 py-2 border rounded-lg focus:ring-2 focus:ring-green-500 outline-none" />
            </div>
            <div>
              <label className="block text-sm font-medium text-gray-700 mb-1">Email</label>
              <input type="email" value={user?.email || ''} disabled
                className="w-full px-4 py-2 border rounded-lg bg-gray-50 text-gray-500 cursor-not-allowed" />
              <p className="text-xs text-gray-400 mt-1">Email cannot be changed</p>
            </div>
            <button type="submit" disabled={saving}
              className="flex items-center gap-2 px-4 py-2 bg-green-600 text-white rounded-lg hover:bg-green-700 disabled:opacity-50">
              <Save size={16} /> {saving ? 'Saving...' : 'Save Changes'}
            </button>
          </form>
        </div>

        {/* Email verification */}
        <div className="bg-white rounded-xl border p-6">
          <div className="flex items-center gap-2 mb-3">
            <Mail size={18} className="text-green-600" />
            <h2 className="font-semibold">Email verification</h2>
          </div>
          {user?.is_verified ? (
            <p className="text-sm text-green-700">Your email is verified.</p>
          ) : (
            <div className="space-y-2">
              <p className="text-sm text-amber-700">Your email is not verified yet.</p>
              <button type="button" onClick={resendVerification}
                className="text-sm px-3 py-1.5 border rounded-lg hover:bg-gray-50">
                Resend verification email
              </button>
            </div>
          )}
        </div>

        {/* 2FA */}
        <div className="bg-white rounded-xl border p-6">
          <div className="flex items-center gap-2 mb-3">
            <Shield size={18} className="text-green-600" />
            <h2 className="font-semibold">Two-factor authentication (TOTP)</h2>
          </div>
          <p className="text-sm text-gray-500 mb-4">
            Add an authenticator app (Google Authenticator, Authy, 1Password) for an extra login step.
          </p>

          {twofaEnabled ? (
            <div className="space-y-3">
              <p className="text-sm text-green-700 font-medium">2FA is enabled on your account.</p>
              <input type="text" maxLength={8} placeholder="Code to disable" value={code}
                onChange={(e) => setCode(e.target.value.replace(/\s/g, ''))}
                className="w-full px-4 py-2 border rounded-lg focus:ring-2 focus:ring-green-500 outline-none" />
              <button type="button" disabled={twofaBusy || code.length < 6} onClick={disable2fa}
                className="px-4 py-2 border border-red-300 text-red-600 rounded-lg hover:bg-red-50 disabled:opacity-50 text-sm">
                Disable 2FA
              </button>
            </div>
          ) : setup ? (
            <div className="space-y-3">
              <p className="text-sm text-gray-600">Scan this QR code, then enter a code to confirm:</p>
              {/* eslint-disable-next-line @next/next/no-img-element */}
              <img src={setup.qr_code} alt="2FA QR code" className="mx-auto w-48 h-48 border rounded-lg" />
              <p className="text-xs text-gray-400 break-all text-center">Manual key: {setup.secret}</p>
              <input type="text" maxLength={8} placeholder="000000" value={code}
                onChange={(e) => setCode(e.target.value.replace(/\s/g, ''))}
                className="w-full px-4 py-2 border rounded-lg focus:ring-2 focus:ring-green-500 outline-none tracking-widest text-center" />
              <div className="flex gap-2">
                <button type="button" disabled={twofaBusy || code.length < 6} onClick={enable2fa}
                  className="flex-1 px-4 py-2 bg-green-600 text-white rounded-lg hover:bg-green-700 disabled:opacity-50 text-sm">
                  Enable 2FA
                </button>
                <button type="button" onClick={() => setSetup(null)}
                  className="px-4 py-2 border rounded-lg text-sm hover:bg-gray-50">
                  Cancel
                </button>
              </div>
            </div>
          ) : (
            <button type="button" disabled={twofaBusy} onClick={start2faSetup}
              className="px-4 py-2 bg-green-600 text-white rounded-lg hover:bg-green-700 disabled:opacity-50 text-sm">
              Set up 2FA
            </button>
          )}
        </div>

        <div className="bg-white rounded-xl border p-6">
          <h2 className="font-semibold mb-3">Account Info</h2>
          <div className="space-y-2 text-sm">
            <div className="flex justify-between py-1 border-b">
              <span className="text-gray-500">Role</span>
              <span className="capitalize">{user?.role}</span>
            </div>
            <div className="flex justify-between py-1 border-b">
              <span className="text-gray-500">Status</span>
              <span className={user?.is_active ? 'text-green-600' : 'text-red-600'}>
                {user?.is_active ? 'Active' : 'Inactive'}
              </span>
            </div>
            <div className="flex justify-between py-1 border-b">
              <span className="text-gray-500">Verified</span>
              <span>{user?.is_verified ? 'Yes' : 'No'}</span>
            </div>
            <div className="flex justify-between py-1 border-b">
              <span className="text-gray-500">2FA</span>
              <span>{twofaEnabled ? 'Enabled' : 'Off'}</span>
            </div>
            <div className="flex justify-between py-1">
              <span className="text-gray-500">Tenant</span>
              <span>{user?.tenant_id ?? 'Platform'}</span>
            </div>
          </div>
        </div>
      </div>
    </PanelLayout>
  );
}
