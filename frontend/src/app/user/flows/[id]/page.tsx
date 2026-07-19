'use client';
import PanelLayout from '@/components/layout/PanelLayout';
import { userAPI } from '@/lib/api';
import { useState, useEffect } from 'react';
import { useRouter, useParams } from 'next/navigation';
import toast from 'react-hot-toast';
import { Save, Play, Trash2, MessageSquare, GitBranch, Webhook, Brain, Database, Tags } from 'lucide-react';

const NODE_TYPES = [
  { type: 'send_message', label: 'Send Message', icon: MessageSquare, color: 'text-green-600' },
  { type: 'condition', label: 'Condition', icon: GitBranch, color: 'text-orange-600' },
  { type: 'request_api', label: 'API Request', icon: Webhook, color: 'text-blue-600' },
  { type: 'ai_response', label: 'AI Response', icon: Brain, color: 'text-purple-600' },
  { type: 'set_tag', label: 'Set Tag', icon: Tags, color: 'text-pink-600' },
  { type: 'input', label: 'User Input', icon: Database, color: 'text-indigo-600' },
];

export default function EditFlowPage() {
  const router = useRouter();
  const params = useParams();
  const [loading, setLoading] = useState(true);
  const [name, setName] = useState('');
  const [description, setDescription] = useState('');
  const [trigger, setTrigger] = useState('message');
  const [nodes, setNodes] = useState<any[]>([]);
  const [edges, setEdges] = useState<any[]>([]);
  const [saving, setSaving] = useState(false);
  const [nodeCounter, setNodeCounter] = useState(0);

  useEffect(() => {
    const flowId = params.id as string;
    if (!flowId) return;
    userAPI.getFlows().then(({ data }) => {
      const flow = data.find((f: any) => f.id === parseInt(flowId));
      if (flow) {
        setName(flow.name);
        setDescription(flow.description || '');
        setTrigger(flow.trigger);
        setNodes(flow.nodes || []);
        setEdges(flow.edges || []);
      } else {
        toast.error('Flow not found');
        router.push('/user/flows');
      }
    }).catch(() => {
      toast.error('Failed to load flow');
      router.push('/user/flows');
    }).finally(() => setLoading(false));
  }, [params.id, router]);

  const addNode = (type: string) => {
    const id = `node_${nodeCounter}`;
    setNodeCounter(c => c + 1);
    const newNode = {
      id,
      type,
      data: { label: type, text: '', variable: '', operator: 'equals', value: '', url: '', method: 'GET', provider: 'openai', model: 'gpt-3.5-turbo', prompt: '', tag: '' },
      position: { x: 200 + nodes.length * 30, y: 200 + nodes.length * 80 }
    };
    setNodes([...nodes, newNode]);
  };

  const updateNodeData = (id: string, data: Record<string, any>) => {
    setNodes(nodes.map(n => n.id === id ? { ...n, data: { ...n.data, ...data } } : n));
  };

  const removeNode = (id: string) => {
    setNodes(nodes.filter(n => n.id !== id));
    setEdges(edges.filter(e => e.source !== id && e.target !== id));
  };

  const handleSave = async () => {
    if (!name) { toast.error('Flow name is required'); return; }
    setSaving(true);
    try {
      await userAPI.updateFlow(parseInt(params.id as string), {
        name, description, trigger, nodes, edges
      });
      toast.success('Flow updated!');
      router.push('/user/flows');
    } catch (err: any) {
      toast.error(err.response?.data?.detail || 'Failed to save');
    } finally {
      setSaving(false);
    }
  };

  if (loading) return <PanelLayout><div className="p-8 text-center text-gray-500">Loading...</div></PanelLayout>;

  return (
    <PanelLayout>
      <div className="flex items-center justify-between mb-4">
        <div className="flex items-center gap-4">
          <h1 className="text-2xl font-bold">Edit Flow</h1>
          <input type="text" value={name} onChange={(e) => setName(e.target.value)}
            placeholder="Flow Name" className="px-3 py-1.5 border rounded-lg text-sm w-48 focus:ring-2 focus:ring-green-500 outline-none" />
        </div>
        <div className="flex items-center gap-2">
          <button onClick={handleSave} disabled={saving}
            className="flex items-center gap-2 px-4 py-2 bg-green-600 text-white rounded-lg hover:bg-green-700 disabled:opacity-50">
            <Save size={16} /> {saving ? 'Saving...' : 'Save Flow'}
          </button>
        </div>
      </div>

      <div className="grid grid-cols-[200px_1fr] gap-4 h-[calc(100vh-12rem)]">
        <div className="bg-white rounded-xl border p-3 space-y-2 overflow-y-auto">
          <p className="text-xs font-medium text-gray-500 uppercase mb-2">Nodes</p>
          {NODE_TYPES.map((nt) => (
            <button key={nt.type} onClick={() => addNode(nt.type)}
              className="w-full flex items-center gap-2 px-3 py-2 text-sm border rounded-lg hover:bg-gray-50 transition-colors">
              <nt.icon size={16} className={nt.color} />
              {nt.label}
            </button>
          ))}
        </div>

        <div className="bg-white rounded-xl border p-4 overflow-y-auto">
          {nodes.length === 0 ? (
            <div className="flex items-center justify-center h-full text-gray-400">
              <div className="text-center">
                <GitBranch size={48} className="mx-auto mb-3 text-gray-300" />
                <p>Click a node type from the left to start building your flow</p>
              </div>
            </div>
          ) : (
            <div className="space-y-4">
              <div className="bg-green-50 border border-green-200 rounded-xl p-4">
                <div className="flex items-center gap-2 mb-2">
                  <Play size={16} className="text-green-600" />
                  <span className="text-sm font-medium">Trigger: {trigger}</span>
                  <select value={trigger} onChange={(e) => setTrigger(e.target.value)}
                    className="ml-2 text-xs border rounded px-2 py-1">
                    <option value="message">Incoming Message</option>
                    <option value="keyword">Keyword</option>
                    <option value="webhook">Webhook</option>
                  </select>
                  <input type="text" value={description} onChange={(e) => setDescription(e.target.value)}
                    placeholder="Description (optional)" className="ml-2 px-2 py-1 border rounded text-xs flex-1" />
                </div>
              </div>
              {nodes.map((node, index) => (
                <div key={node.id} className="bg-white border rounded-xl p-4 shadow-sm">
                  <div className="flex items-center justify-between mb-3">
                    <div className="flex items-center gap-2">
                      <span className="text-xs bg-gray-100 px-2 py-0.5 rounded">{index + 1}</span>
                      <span className="font-medium text-sm capitalize">{node.type.replace('_', ' ')}</span>
                    </div>
                    <button onClick={() => removeNode(node.id)} className="p-1 hover:bg-red-50 rounded">
                      <Trash2 size={14} className="text-red-500" />
                    </button>
                  </div>

                  {node.type === 'send_message' && (
                    <textarea value={node.data.text} onChange={(e) => updateNodeData(node.id, { text: e.target.value })}
                      placeholder="Message text (use {{contact.name}}, {{message.content}})"
                      className="w-full px-3 py-2 border rounded-lg text-sm focus:ring-2 focus:ring-green-500 outline-none" rows={3} />
                  )}

                  {node.type === 'condition' && (
                    <div className="space-y-2">
                      <select value={node.data.operator} onChange={(e) => updateNodeData(node.id, { operator: e.target.value })}
                        className="w-full px-3 py-2 border rounded-lg text-sm">
                        <option value="equals">Equals</option>
                        <option value="contains">Contains</option>
                        <option value="regex">Regex</option>
                      </select>
                      <input type="text" value={node.data.value} onChange={(e) => updateNodeData(node.id, { value: e.target.value })}
                        placeholder="Value to match" className="w-full px-3 py-2 border rounded-lg text-sm" />
                    </div>
                  )}

                  {node.type === 'request_api' && (
                    <div className="space-y-2">
                      <select value={node.data.method} onChange={(e) => updateNodeData(node.id, { method: e.target.value })}
                        className="w-full px-3 py-2 border rounded-lg text-sm">
                        <option value="GET">GET</option>
                        <option value="POST">POST</option>
                        <option value="PUT">PUT</option>
                        <option value="DELETE">DELETE</option>
                      </select>
                      <input type="url" value={node.data.url} onChange={(e) => updateNodeData(node.id, { url: e.target.value })}
                        placeholder="API URL" className="w-full px-3 py-2 border rounded-lg text-sm" />
                    </div>
                  )}

                  {node.type === 'ai_response' && (
                    <div className="space-y-2">
                      <select value={node.data.provider} onChange={(e) => updateNodeData(node.id, { provider: e.target.value })}
                        className="w-full px-3 py-2 border rounded-lg text-sm">
                        <option value="openai">OpenAI (GPT)</option>
                        <option value="gemini">Google Gemini</option>
                        <option value="deepseek">DeepSeek</option>
                      </select>
                      <textarea value={node.data.prompt} onChange={(e) => updateNodeData(node.id, { prompt: e.target.value })}
                        placeholder="AI Prompt" className="w-full px-3 py-2 border rounded-lg text-sm" rows={3} />
                    </div>
                  )}

                  {node.type === 'set_tag' && (
                    <input type="text" value={node.data.tag} onChange={(e) => updateNodeData(node.id, { tag: e.target.value })}
                      placeholder="Tag name" className="w-full px-3 py-2 border rounded-lg text-sm" />
                  )}

                  {node.type === 'input' && (
                    <input type="text" value={node.data.variable} onChange={(e) => updateNodeData(node.id, { variable: e.target.value })}
                      placeholder="Variable name (e.g., user_email)" className="w-full px-3 py-2 border rounded-lg text-sm" />
                  )}
                </div>
              ))}
            </div>
          )}
        </div>
      </div>
    </PanelLayout>
  );
}
