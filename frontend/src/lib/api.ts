import axios from 'axios';

const API_URL = process.env.NEXT_PUBLIC_API_URL || '';

const api = axios.create({
  baseURL: API_URL,
  headers: { 'Content-Type': 'application/json' },
});

api.interceptors.request.use((config) => {
  if (typeof window !== 'undefined') {
    const token = localStorage.getItem('token');
    if (token) {
      config.headers.Authorization = `Bearer ${token}`;
    }
  }
  return config;
});

api.interceptors.response.use(
  (response) => response,
  (error) => {
    if (error.response?.status === 401 && typeof window !== 'undefined') {
      localStorage.removeItem('token');
      localStorage.removeItem('user');
      window.location.href = '/login';
    }
    return Promise.reject(error);
  }
);

export default api;

export const authAPI = {
  login: (email: string, password: string) =>
    api.post('/api/auth/login', { email, password }),
  register: (data: { name: string; email: string; password: string; phone?: string }) =>
    api.post('/api/auth/register', data),
  getMe: () => api.get('/api/auth/me'),
  updateMe: (data: any) => api.put('/api/auth/me', data),
};

export const adminAPI = {
  getDashboard: () => api.get('/api/admin/dashboard'),
  getUsers: (params?: any) => api.get('/api/admin/users', { params }),
  getUser: (id: number) => api.get(`/api/admin/users/${id}`),
  updateUser: (id: number, data: any) => api.put(`/api/admin/users/${id}`, data),
  deleteUser: (id: number) => api.delete(`/api/admin/users/${id}`),
  getPlans: () => api.get('/api/admin/plans'),
  createPlan: (data: any) => api.post('/api/admin/plans', data),
  updatePlan: (id: number, data: any) => api.put(`/api/admin/plans/${id}`, data),
  deletePlan: (id: number) => api.delete(`/api/admin/plans/${id}`),
  getOrders: (params?: any) => api.get('/api/admin/orders', { params }),
  getSettings: () => api.get('/api/admin/settings'),
  updateSetting: (key: string, value: any) => api.put(`/api/admin/settings/${key}`, value),
  getMessages: (params?: any) => api.get('/api/admin/messages', { params }),
};

export const userAPI = {
  getDashboard: () => api.get('/api/user/dashboard'),
  getContacts: (params?: any) => api.get('/api/user/contacts', { params }),
  createContact: (data: any) => api.post('/api/user/contacts', data),
  updateContact: (id: number, data: any) => api.put(`/api/user/contacts/${id}`, data),
  deleteContact: (id: number) => api.delete(`/api/user/contacts/${id}`),
  getChats: (params?: any) => api.get('/api/user/chats', { params }),
  getChatMessages: (chatId: number) => api.get(`/api/user/chats/${chatId}/messages`),
  sendMessage: (chatId: number, data: any) => api.post(`/api/user/chats/${chatId}/send`, data),
  updateChatStatus: (chatId: number, status: string) => api.put(`/api/user/chats/${chatId}/status`, null, { params: { status } }),
  getFlows: () => api.get('/api/user/flows'),
  createFlow: (data: any) => api.post('/api/user/flows', data),
  updateFlow: (id: number, data: any) => api.put(`/api/user/flows/${id}`, data),
  deleteFlow: (id: number) => api.delete(`/api/user/flows/${id}`),
  toggleFlow: (id: number) => api.put(`/api/user/flows/${id}/toggle`),
  getTemplates: () => api.get('/api/user/templates'),
  createTemplate: (data: any) => api.post('/api/user/templates', data),
  updateTemplate: (id: number, data: any) => api.put(`/api/user/templates/${id}`, data),
  deleteTemplate: (id: number) => api.delete(`/api/user/templates/${id}`),
  getCampaigns: () => api.get('/api/user/campaigns'),
  createCampaign: (data: any) => api.post('/api/user/campaigns', data),
  updateCampaign: (id: number, data: any) => api.put(`/api/user/campaigns/${id}`, data),
  deleteCampaign: (id: number) => api.delete(`/api/user/campaigns/${id}`),
  sendCampaign: (id: number) => api.post(`/api/user/campaigns/${id}/send`),
  getWebhooks: () => api.get('/api/user/webhooks'),
  createWebhook: (data: any) => api.post('/api/user/webhooks', data),
  updateWebhook: (id: number, data: any) => api.put(`/api/user/webhooks/${id}`, data),
  toggleWebhook: (id: number) => api.post(`/api/user/webhooks/${id}/toggle`),
  deleteWebhook: (id: number) => api.delete(`/api/user/webhooks/${id}`),
};

export const agentAPI = {
  getDashboard: () => api.get('/api/agent/dashboard'),
  getAssignedChats: () => api.get('/api/agent/assigned-chats'),
  getChatMessages: (chatId: number) => api.get(`/api/agent/chats/${chatId}/messages`),
  sendMessage: (chatId: number, data: any) => api.post(`/api/agent/chats/${chatId}/send`, data),
  updateChatStatus: (chatId: number, status: string) => api.put(`/api/agent/chats/${chatId}/status`, null, { params: { status } }),
  getContact: (contactId: number) => api.get(`/api/agent/contacts/${contactId}`),
};

export const publicAPI = {
  getLandingPage: () => api.get('/api/landing-page'),
  submitContact: (data: any) => api.post('/api/contact', data),
  getFlowTemplates: () => api.get('/api/templates/flow'),
};
