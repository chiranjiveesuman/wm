export interface User {
  id: number;
  name: string;
  email: string;
  role: 'admin' | 'user' | 'agent';
  is_active: boolean;
  is_verified: boolean;
  avatar?: string;
  phone?: string;
  plan_id?: number;
  plan_expiry?: string;
  api_key?: string;
  settings?: Record<string, any>;
  tenant_id?: number | null;
  is_2fa_enabled?: boolean;
  created_at?: string;
}

export interface Plan {
  id: number;
  name: string;
  description?: string;
  price: number;
  duration_days: number;
  is_active: boolean;
  max_contacts: number;
  max_chats: number;
  max_flows: number;
  max_campaigns: number;
  max_agents: number;
  max_templates: number;
  max_broadcast_per_month: number;
  features?: string[];
  addons?: Record<string, any>;
  created_at?: string;
}

export interface Contact {
  id: number;
  user_id: number;
  name?: string;
  phone: string;
  email?: string;
  notes?: string;
  tags?: string[];
  custom_fields?: Record<string, any>;
  is_blocked: boolean;
  created_at?: string;
  updated_at?: string;
}

export interface Chat {
  id: number;
  user_id: number;
  contact_id: number;
  agent_id?: number;
  status: 'active' | 'resolved' | 'pending';
  tags?: string[];
  is_unread: boolean;
  channel: string;
  contact?: Contact;
  last_message?: Message;
  created_at?: string;
  updated_at?: string;
}

export interface Message {
  id: number;
  chat_id: number;
  sender_type: 'contact' | 'user' | 'agent' | 'system';
  sender_id?: number;
  content?: string;
  message_type: string;
  media_url?: string;
  is_read: boolean;
  created_at?: string;
}

export interface Flow {
  id: number;
  user_id: number;
  name: string;
  description?: string;
  trigger: string;
  trigger_keyword?: string;
  is_active: boolean;
  is_template: boolean;
  nodes: any[];
  edges: any[];
  created_at?: string;
  updated_at?: string;
}

export interface Template {
  id: number;
  user_id: number;
  name: string;
  category: string;
  language: string;
  header_type?: string;
  header_content?: string;
  body_content: string;
  footer_content?: string;
  buttons?: any[];
  meta_template_id?: string;
  status: string;
  is_active: boolean;
  created_at?: string;
}

export interface Campaign {
  id: number;
  user_id: number;
  name: string;
  template_id?: number;
  contact_list_id?: number;
  scheduled_at?: string;
  status: string;
  total_contacts: number;
  sent_count: number;
  failed_count: number;
  created_at?: string;
}

export interface Webhook {
  id: number;
  user_id: number;
  name: string;
  url: string;
  events?: string[];
  secret?: string;
  is_active: boolean;
  created_at?: string;
}

export interface DashboardStats {
  total_chats: number;
  active_chats: number;
  resolved_chats: number;
  total_contacts: number;
  total_campaigns: number;
  total_templates: number;
  total_flows: number;
  messages_sent_today: number;
}
