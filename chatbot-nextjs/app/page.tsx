'use client';

import { useAuthStore } from '@/store/useAuthStore';
import { Sidebar } from '@/components/Sidebar';
import { Chat } from '@/components/Chat';
import { Bot, Shield, Zap, Database, Search } from 'lucide-react';

export default function Home() {
  const { isLoggedIn } = useAuthStore();

  return (
    <div className="flex h-screen bg-slate-950">
      <Sidebar />
      <main className="flex-1 relative overflow-hidden">
        {isLoggedIn ? (
          <Chat />
        ) : (
          <div className="flex items-center justify-center h-full p-8 relative z-10">
            {/* Background Gradients */}
            <div className="absolute top-0 left-0 w-full h-full overflow-hidden pointer-events-none -z-10">
              <div className="absolute top-[-10%] right-[-5%] w-[600px] h-[600px] rounded-full bg-indigo-500/10 blur-[120px]" />
              <div className="absolute bottom-[-10%] left-[-5%] w-[600px] h-[600px] rounded-full bg-emerald-500/10 blur-[120px]" />
            </div>

            <div className="text-center max-w-3xl">
              <div className="mb-8 flex justify-center">
                <div className="w-20 h-20 rounded-3xl bg-gradient-to-br from-indigo-500 to-purple-600 flex items-center justify-center shadow-2xl shadow-indigo-500/30">
                  <Bot className="w-10 h-10 text-white" />
                </div>
              </div>

              <h1 className="text-4xl md:text-5xl font-bold mb-6 text-white tracking-tight">
                AI Document Assistant
              </h1>
              <p className="text-xl text-slate-400 mb-12 max-w-2xl mx-auto leading-relaxed">
                Unlock the power of your documents with advanced AI. Analyze, query, and extract insights from your data in seconds.
              </p>

              <div className="grid grid-cols-1 md:grid-cols-2 gap-6 text-left">
                <div className="p-6 rounded-2xl bg-slate-900/50 border border-slate-800 hover:border-indigo-500/50 transition-colors group">
                  <div className="w-10 h-10 rounded-lg bg-indigo-500/10 flex items-center justify-center mb-4 group-hover:bg-indigo-500/20 transition-colors">
                    <Database className="w-5 h-5 text-indigo-400" />
                  </div>
                  <h3 className="text-lg font-semibold text-white mb-2">Document Analysis</h3>
                  <p className="text-slate-400 text-sm">Upload PDFs and get instant answers with page citations and visual context.</p>
                </div>

                <div className="p-6 rounded-2xl bg-slate-900/50 border border-slate-800 hover:border-emerald-500/50 transition-colors group">
                  <div className="w-10 h-10 rounded-lg bg-emerald-500/10 flex items-center justify-center mb-4 group-hover:bg-emerald-500/20 transition-colors">
                    <Shield className="w-5 h-5 text-emerald-400" />
                  </div>
                  <h3 className="text-lg font-semibold text-white mb-2">Secure & Private</h3>
                  <p className="text-slate-400 text-sm">Your data is processed securely with enterprise-grade protection standards.</p>
                </div>

                <div className="p-6 rounded-2xl bg-slate-900/50 border border-slate-800 hover:border-purple-500/50 transition-colors group">
                  <div className="w-10 h-10 rounded-lg bg-purple-500/10 flex items-center justify-center mb-4 group-hover:bg-purple-500/20 transition-colors">
                    <Search className="w-5 h-5 text-purple-400" />
                  </div>
                  <h3 className="text-lg font-semibold text-white mb-2">Smart Search</h3>
                  <p className="text-slate-400 text-sm">Find exactly what you need across all your documents with semantic search.</p>
                </div>

                <div className="p-6 rounded-2xl bg-slate-900/50 border border-slate-800 hover:border-blue-500/50 transition-colors group">
                  <div className="w-10 h-10 rounded-lg bg-blue-500/10 flex items-center justify-center mb-4 group-hover:bg-blue-500/20 transition-colors">
                    <Zap className="w-5 h-5 text-blue-400" />
                  </div>
                  <h3 className="text-lg font-semibold text-white mb-2">Instant Insights</h3>
                  <p className="text-slate-400 text-sm">Generate summaries, extract data points, and visualize trends automatically.</p>
                </div>
              </div>

              <p className="mt-12 text-slate-500 text-sm">
                Sign in using the sidebar to access your workspace
              </p>
            </div>
          </div>
        )}
      </main>
    </div>
  );
}
