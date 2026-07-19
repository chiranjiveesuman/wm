'use client';
import PanelLayout from '@/components/layout/PanelLayout';
import { adminAPI } from '@/lib/api';
import { useEffect, useState } from 'react';
import toast from 'react-hot-toast';

export default function AdminSettingsPage() {
  const [settings, setSettings] = useState<Record<string, any>>({});

  useEffect(() => {
    adminAPI.getSettings().then(({ data }) => setSettings(data || {}));
  }, []);

  const updateSetting = async (key: string, value: any) => {
    try {
      await adminAPI.updateSetting(key, { value });
      setSettings({ ...settings, [key]: { value } });
      toast.success(`${key} updated`);
    } catch { toast.error('Failed to update'); }
  };

  return (
    <PanelLayout>
      <h1 className="text-2xl font-bold mb-6">System Settings</h1>
      <div className="bg-white rounded-xl border p-6 max-w-2xl space-y-4">
        <div>
          <label className="block text-sm font-medium mb-1">Site Name</label>
          <input type="text" value={settings.site_name?.value || ''}
            onChange={(e) => updateSetting('site_name', e.target.value)}
            className="w-full px-4 py-2 border rounded-lg focus:ring-2 focus:ring-green-500 outline-none" />
        </div>
        <div>
          <label className="block text-sm font-medium mb-1">Site Description</label>
          <textarea value={settings.site_description?.value || ''} rows={3}
            onChange={(e) => updateSetting('site_description', e.target.value)}
            className="w-full px-4 py-2 border rounded-lg focus:ring-2 focus:ring-green-500 outline-none" />
        </div>
        <div>
          <label className="block text-sm font-medium mb-1">Theme Color</label>
          <div className="flex items-center gap-3">
            <input type="color" value={settings.theme_color?.value || '#25D366'}
              onChange={(e) => updateSetting('theme_color', e.target.value)}
              className="w-10 h-10 rounded cursor-pointer" />
            <span className="text-sm text-gray-500">{settings.theme_color?.value || '#25D366'}</span>
          </div>
        </div>
        <div>
          <label className="block text-sm font-medium mb-1">Default Language</label>
          <select value={settings.default_language?.value || 'en'}
            onChange={(e) => updateSetting('default_language', e.target.value)}
            className="w-full px-4 py-2 border rounded-lg focus:ring-2 focus:ring-green-500 outline-none">
            <option value="en">English</option>
            <option value="es">Spanish</option>
            <option value="fr">French</option>
            <option value="de">German</option>
            <option value="pt">Portuguese</option>
          </select>
        </div>
        <div>
          <label className="block text-sm font-medium mb-1">Currency</label>
          <select value={settings.currency?.value || 'USD'}
            onChange={(e) => updateSetting('currency', e.target.value)}
            className="w-full px-4 py-2 border rounded-lg focus:ring-2 focus:ring-green-500 outline-none">
            <option value="USD">USD</option>
            <option value="EUR">EUR</option>
            <option value="GBP">GBP</option>
            <option value="INR">INR</option>
            <option value="BRL">BRL</option>
          </select>
        </div>
      </div>
    </PanelLayout>
  );
}
