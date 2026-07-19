'use client';
import Link from 'next/link';
import { MessageSquare, Workflow, Bot, Send, Shield, Globe, Menu, X } from 'lucide-react';
import { useState } from 'react';

export default function LandingPage() {
  const [mobileMenu, setMobileMenu] = useState(false);

  return (
    <div className="min-h-screen bg-white">
      <header className="border-b sticky top-0 bg-white/95 backdrop-blur z-50">
        <div className="max-w-7xl mx-auto px-4 py-4 flex items-center justify-between">
          <Link href="/" className="text-2xl font-bold text-green-600">WhatsCRM</Link>
          <nav className="hidden md:flex items-center gap-6">
            <Link href="#features" className="text-sm text-gray-600 hover:text-green-600">Features</Link>
            <Link href="#pricing" className="text-sm text-gray-600 hover:text-green-600">Pricing</Link>
            <Link href="/login" className="text-sm text-gray-600 hover:text-green-600">Sign In</Link>
            <Link href="/register"
              className="px-4 py-2 bg-green-600 text-white rounded-lg text-sm hover:bg-green-700">Get Started</Link>
          </nav>
          <button className="md:hidden" onClick={() => setMobileMenu(!mobileMenu)}>
            {mobileMenu ? <X size={24} /> : <Menu size={24} />}
          </button>
        </div>
        {mobileMenu && (
          <div className="md:hidden border-t p-4 space-y-3">
            <Link href="#features" className="block text-sm" onClick={() => setMobileMenu(false)}>Features</Link>
            <Link href="#pricing" className="block text-sm" onClick={() => setMobileMenu(false)}>Pricing</Link>
            <Link href="/login" className="block text-sm" onClick={() => setMobileMenu(false)}>Sign In</Link>
            <Link href="/register" className="block text-sm font-medium text-green-600" onClick={() => setMobileMenu(false)}>Get Started</Link>
          </div>
        )}
      </header>

      <section className="max-w-7xl mx-auto px-4 py-20 md:py-32">
        <div className="text-center max-w-3xl mx-auto">
          <h1 className="text-4xl md:text-6xl font-bold text-gray-900 leading-tight">
            WhatsApp CRM & <span className="text-green-600">Automation</span> Platform
          </h1>
          <p className="text-lg md:text-xl text-gray-500 mt-6">
            Manage conversations, automate workflows with AI-powered chatbots, broadcast messages, 
            and scale your WhatsApp business operations from one unified dashboard.
          </p>
          <div className="flex items-center justify-center gap-4 mt-8">
            <Link href="/register"
              className="px-6 py-3 bg-green-600 text-white rounded-lg font-medium hover:bg-green-700">
              Start Free Trial
            </Link>
            <Link href="/login"
              className="px-6 py-3 border rounded-lg font-medium hover:bg-gray-50">
              Sign In
            </Link>
          </div>
          <div className="mt-6 text-xs text-gray-400">
            <p>Demo: admin@admin.com / Password@123 | user@user.com / password | john@agent.com / password</p>
          </div>
        </div>
      </section>

      <section id="features" className="bg-gray-50 py-20">
        <div className="max-w-7xl mx-auto px-4">
          <h2 className="text-3xl font-bold text-center mb-12">Powerful Features</h2>
          <div className="grid grid-cols-1 md:grid-cols-2 lg:grid-cols-3 gap-8">
            {[
              { icon: MessageSquare, title: 'Unified Inbox', desc: 'Manage all WhatsApp conversations in one centralized inbox with CRM features.' },
              { icon: Workflow, title: 'Flow Builder', desc: 'Create sophisticated automation workflows with drag-and-drop interface.' },
              { icon: Bot, title: 'AI Chatbot', desc: 'Automate conversations with OpenAI, Gemini, and DeepSeek integration.' },
              { icon: Send, title: 'Broadcasting', desc: 'Send bulk campaigns, templates, and interactive messages.' },
              { icon: Shield, title: 'Multi-Role Access', desc: 'Admin, User, and Agent panels with granular permissions.' },
              { icon: Globe, title: 'API Access', desc: 'RESTful API for custom integrations and webhook automation.' },
            ].map((f) => (
              <div key={f.title} className="bg-white p-6 rounded-xl border hover:shadow-md transition-shadow">
                <div className="w-12 h-12 bg-green-100 rounded-lg flex items-center justify-center mb-4">
                  <f.icon className="text-green-600" size={24} />
                </div>
                <h3 className="text-lg font-semibold mb-2">{f.title}</h3>
                <p className="text-sm text-gray-500">{f.desc}</p>
              </div>
            ))}
          </div>
        </div>
      </section>

      <section id="pricing" className="py-20">
        <div className="max-w-7xl mx-auto px-4">
          <h2 className="text-3xl font-bold text-center mb-12">Simple Pricing</h2>
          <div className="grid grid-cols-1 md:grid-cols-4 gap-6">
            {[
              { name: 'Free', price: '$0', desc: 'For getting started', features: ['Basic Inbox', '2 Flows', '50 Contacts', 'Basic Templates'] },
              { name: 'Starter', price: '$29', desc: 'For small businesses', features: ['Advanced Inbox', '10 Flows', '500 Contacts', 'Campaigns', '2 Agents'] },
              { name: 'Professional', price: '$79', desc: 'For growing teams', features: ['Everything in Starter', '50 Flows', '2000 Contacts', '10 Agents', 'AI Chatbot', 'API Access'] },
              { name: 'Enterprise', price: '$199', desc: 'For large organizations', features: ['Unlimited Everything', 'API Access', 'AI Chatbot', 'Priority Support', 'Custom Integrations'] },
            ].map((p) => (
              <div key={p.name} className="bg-white rounded-xl border p-6 hover:shadow-lg transition-shadow">
                <h3 className="text-lg font-bold">{p.name}</h3>
                <p className="text-3xl font-bold mt-2">{p.price}<span className="text-sm font-normal text-gray-500">/mo</span></p>
                <p className="text-sm text-gray-500 mt-1">{p.desc}</p>
                <ul className="mt-4 space-y-2">
                  {p.features.map((f) => (
                    <li key={f} className="text-sm flex items-center gap-2">
                      <span className="text-green-600">✓</span> {f}
                    </li>
                  ))}
                </ul>
                <Link href="/register"
                  className="mt-6 block text-center px-4 py-2 border rounded-lg text-sm font-medium hover:bg-gray-50">
                  Get Started
                </Link>
              </div>
            ))}
          </div>
        </div>
      </section>

      <footer className="bg-gray-900 text-white py-12">
        <div className="max-w-7xl mx-auto px-4 text-center">
          <h3 className="text-xl font-bold text-green-400 mb-2">WhatsCRM</h3>
          <p className="text-sm text-gray-400">WhatsApp CRM & Automation Platform</p>
          <div className="mt-6 text-xs text-gray-500">
            &copy; 2026 WhatsCRM. All rights reserved.
          </div>
        </div>
      </footer>
    </div>
  );
}
