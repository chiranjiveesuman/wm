'use client';
import PanelLayout from '@/components/layout/PanelLayout';
import { agentAPI } from '@/lib/api';
import { useEffect, useState, useRef } from 'react';
import { Chat, Message } from '@/types';
import { Send, MessageSquare } from 'lucide-react';
import toast from 'react-hot-toast';

export default function AgentInboxPage() {
  const [chats, setChats] = useState<Chat[]>([]);
  const [selectedChat, setSelectedChat] = useState<Chat | null>(null);
  const [messages, setMessages] = useState<Message[]>([]);
  const [newMessage, setNewMessage] = useState('');
  const messagesEndRef = useRef<HTMLDivElement>(null);

  useEffect(() => {
    agentAPI.getAssignedChats().then(({ data }) => setChats(data));
  }, []);

  useEffect(() => {
    if (selectedChat) {
      agentAPI.getChatMessages(selectedChat.id).then(({ data }) => setMessages(data));
    }
  }, [selectedChat]);

  useEffect(() => {
    messagesEndRef.current?.scrollIntoView({ behavior: 'smooth' });
  }, [messages]);

  const sendMessage = async () => {
    if (!newMessage.trim() || !selectedChat) return;
    try {
      const { data } = await agentAPI.sendMessage(selectedChat.id, {
        content: newMessage, message_type: 'text'
      });
      setMessages([...messages, data]);
      setNewMessage('');
    } catch {
      toast.error('Failed to send');
    }
  };

  return (
    <PanelLayout>
      <div className="flex h-[calc(100vh-8rem)] bg-white rounded-xl border overflow-hidden">
        <div className="w-72 border-r flex flex-col">
          <div className="p-3 border-b font-medium">Assigned Chats</div>
          <div className="flex-1 overflow-y-auto">
            {chats.map((chat) => (
              <div key={chat.id} onClick={() => setSelectedChat(chat)}
                className={`p-3 border-b cursor-pointer hover:bg-gray-50 ${selectedChat?.id === chat.id ? 'bg-green-50' : ''}`}>
                <div className="flex items-center gap-3">
                  <div className="w-9 h-9 rounded-full bg-green-100 flex items-center justify-center text-green-700 font-medium">
                    {chat.contact?.name?.[0]?.toUpperCase() || '?'}
                  </div>
                  <div className="flex-1 min-w-0">
                    <p className="text-sm font-medium truncate">{chat.contact?.name || chat.contact?.phone}</p>
                    <p className="text-xs text-gray-500 truncate">{chat.last_message?.content}</p>
                    <span className={`text-xs px-1.5 py-0.5 rounded ${
                      chat.status === 'active' ? 'bg-green-100 text-green-700' : 'bg-gray-100'
                    }`}>{chat.status}</span>
                  </div>
                </div>
              </div>
            ))}
          </div>
        </div>

        {selectedChat ? (
          <div className="flex-1 flex flex-col">
            <div className="p-3 border-b font-medium">
              {selectedChat.contact?.name || 'Unknown'}
            </div>
            <div className="flex-1 overflow-y-auto p-4 space-y-3 bg-gray-50">
              {messages.map((msg) => (
                <div key={msg.id} className={`flex ${msg.sender_type === 'contact' ? '' : 'justify-end'}`}>
                  <div className={`max-w-[75%] rounded-xl px-4 py-2 ${
                    msg.sender_type === 'contact' ? 'bg-white border' : 'bg-green-600 text-white'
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
            <div className="p-3 border-t">
              <div className="flex gap-2">
                <input type="text" value={newMessage}
                  onChange={(e) => setNewMessage(e.target.value)}
                  onKeyDown={(e) => e.key === 'Enter' && sendMessage()}
                  placeholder="Reply..." className="flex-1 px-4 py-2 border rounded-lg focus:ring-2 focus:ring-green-500 outline-none" />
                <button onClick={sendMessage} className="px-4 py-2 bg-green-600 text-white rounded-lg">
                  <Send size={18} />
                </button>
              </div>
            </div>
          </div>
        ) : (
          <div className="flex-1 flex items-center justify-center text-gray-500">
            <div className="text-center">
              <MessageSquare size={48} className="mx-auto mb-3 text-gray-300" />
              <p>Select a chat to reply</p>
            </div>
          </div>
        )}
      </div>
    </PanelLayout>
  );
}
