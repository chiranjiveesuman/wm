'use client';
import PanelLayout from '@/components/layout/PanelLayout';
import { userAPI } from '@/lib/api';
import { useEffect, useState, useRef } from 'react';
import { Chat, Message } from '@/types';
import { Send, Search, Tag, Check, MessageSquare } from 'lucide-react';
import toast from 'react-hot-toast';

export default function InboxPage() {
  const [chats, setChats] = useState<Chat[]>([]);
  const [selectedChat, setSelectedChat] = useState<Chat | null>(null);
  const [messages, setMessages] = useState<Message[]>([]);
  const [newMessage, setNewMessage] = useState('');
  const [search, setSearch] = useState('');
  const messagesEndRef = useRef<HTMLDivElement>(null);

  useEffect(() => {
    const fetchChats = () => userAPI.getChats({ limit: 50 }).then(({ data }) => setChats(data));
    fetchChats();
    const interval = setInterval(fetchChats, 5000);
    return () => clearInterval(interval);
  }, []);

  useEffect(() => {
    if (!selectedChat) return;
    const fetchMessages = () => userAPI.getChatMessages(selectedChat.id).then(({ data }) => setMessages(data));
    fetchMessages();
    const interval = setInterval(fetchMessages, 5000);
    return () => clearInterval(interval);
  }, [selectedChat]);

  useEffect(() => {
    messagesEndRef.current?.scrollIntoView({ behavior: 'smooth' });
  }, [messages]);

  const sendMessage = async () => {
    if (!newMessage.trim() || !selectedChat) return;
    try {
      const { data } = await userAPI.sendMessage(selectedChat.id, {
        content: newMessage,
        message_type: 'text'
      });
      setMessages([...messages, data]);
      setNewMessage('');
      setChats(chats.map(c => c.id === selectedChat.id ? { ...c, last_message: data } : c));
    } catch {
      toast.error('Failed to send message');
    }
  };

  const filteredChats = chats.filter(c =>
    c.contact?.name?.toLowerCase().includes(search.toLowerCase()) ||
    c.contact?.phone?.includes(search)
  );

  return (
    <PanelLayout>
      <div className="flex h-[calc(100vh-8rem)] bg-white rounded-xl border overflow-hidden">
        <div className="w-80 border-r flex flex-col">
          <div className="p-3 border-b">
            <div className="relative">
              <Search size={16} className="absolute left-3 top-1/2 -translate-y-1/2 text-gray-400" />
              <input
                type="text" placeholder="Search chats..." value={search}
                onChange={(e) => setSearch(e.target.value)}
                className="w-full pl-9 pr-3 py-2 border rounded-lg text-sm focus:ring-2 focus:ring-green-500 outline-none"
              />
            </div>
          </div>
          <div className="flex-1 overflow-y-auto">
            {filteredChats.map((chat) => (
              <div
                key={chat.id}
                onClick={() => setSelectedChat(chat)}
                className={`p-3 border-b cursor-pointer hover:bg-gray-50 transition-colors ${
                  selectedChat?.id === chat.id ? 'bg-green-50' : ''
                }`}
              >
                <div className="flex items-center gap-3">
                  <div className="w-10 h-10 rounded-full bg-green-100 flex items-center justify-center text-green-700 font-medium shrink-0">
                    {chat.contact?.name?.[0]?.toUpperCase() || '?'}
                  </div>
                  <div className="flex-1 min-w-0">
                    <div className="flex items-center justify-between">
                      <p className="text-sm font-medium truncate">{chat.contact?.name || chat.contact?.phone}</p>
                      {chat.is_unread && <div className="w-2 h-2 rounded-full bg-green-500 shrink-0" />}
                    </div>
                    <p className="text-xs text-gray-500 truncate mt-1">
                      {chat.last_message?.content || 'No messages yet'}
                    </p>
                    <div className="flex items-center gap-2 mt-1">
                      <span className={`text-xs px-1.5 py-0.5 rounded capitalize ${
                        chat.status === 'active' ? 'bg-green-100 text-green-700' : 'bg-gray-100 text-gray-600'
                      }`}>{chat.status}</span>
                      <span className="text-xs text-gray-400">{chat.channel}</span>
                    </div>
                  </div>
                </div>
              </div>
            ))}
          </div>
        </div>

        {selectedChat ? (
          <div className="flex-1 flex flex-col">
            <div className="p-3 border-b flex items-center justify-between bg-white">
              <div className="flex items-center gap-3">
                <div className="w-10 h-10 rounded-full bg-green-100 flex items-center justify-center text-green-700 font-medium">
                  {selectedChat.contact?.name?.[0]?.toUpperCase() || '?'}
                </div>
                <div>
                  <p className="font-medium">{selectedChat.contact?.name || 'Unknown'}</p>
                  <p className="text-xs text-gray-500">{selectedChat.contact?.phone}</p>
                </div>
              </div>
              <div className="flex items-center gap-2">
                <button className="p-2 hover:bg-gray-100 rounded-lg" title="Tags">
                  <Tag size={16} className="text-gray-500" />
                </button>
                <button
                  onClick={() => {
                    userAPI.updateChatStatus(selectedChat.id, 'resolved');
                    setSelectedChat({ ...selectedChat, status: 'resolved' });
                  }}
                  className="p-2 hover:bg-gray-100 rounded-lg" title="Resolve"
                >
                  <Check size={16} className="text-gray-500" />
                </button>
              </div>
            </div>

            <div className="flex-1 overflow-y-auto p-4 space-y-3 bg-gray-50">
              {messages.map((msg) => (
                <div key={msg.id} className={`flex ${msg.sender_type === 'contact' ? '' : 'justify-end'}`}>
                  <div className={`max-w-[75%] rounded-xl px-4 py-2 ${
                    msg.sender_type === 'contact'
                      ? 'bg-white border'
                      : 'bg-green-600 text-white'
                  }`}>
                    <p className="text-sm">{msg.content}</p>
                    <p className={`text-xs mt-1 ${msg.sender_type === 'contact' ? 'text-gray-400' : 'text-green-200'}`}>
                      {msg.created_at ? new Date(msg.created_at).toLocaleTimeString() : ''}
                    </p>
                  </div>
                </div>
              ))}
              <div ref={messagesEndRef} />
            </div>

            <div className="p-3 border-t bg-white">
              <div className="flex gap-2">
                <input
                  type="text" value={newMessage}
                  onChange={(e) => setNewMessage(e.target.value)}
                  onKeyDown={(e) => e.key === 'Enter' && sendMessage()}
                  placeholder="Type a message..."
                  className="flex-1 px-4 py-2 border rounded-lg focus:ring-2 focus:ring-green-500 outline-none"
                />
                <button onClick={sendMessage}
                  className="px-4 py-2 bg-green-600 text-white rounded-lg hover:bg-green-700">
                  <Send size={18} />
                </button>
              </div>
            </div>
          </div>
        ) : (
          <div className="flex-1 flex items-center justify-center text-gray-500">
            <div className="text-center">
              <MessageSquare size={48} className="mx-auto mb-3 text-gray-300" />
              <p>Select a chat to start messaging</p>
            </div>
          </div>
        )}
      </div>
    </PanelLayout>
  );
}
