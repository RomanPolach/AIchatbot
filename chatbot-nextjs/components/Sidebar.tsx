'use client';

import { useState } from 'react';
import { useDropzone } from 'react-dropzone';
import { useQuery, useMutation, useQueryClient } from '@tanstack/react-query';
import { useAuthStore } from '@/store/useAuthStore';
import { useChatStore } from '@/store/useChatStore';
import { documentsApi, databaseApi, authApi } from '@/lib/api';
import { Document, TableSchema } from '@/types/api';
import {
  LogIn,
  LogOut,
  Plus,
  FileText,
  Database,
  ChevronDown,
  ChevronRight,
  Upload,
  Trash2,
  Search,
  Settings,
  User,
  UserPlus
} from 'lucide-react';
import { motion, AnimatePresence } from 'framer-motion';
import clsx from 'clsx';

export const Sidebar: React.FC = () => {
  const { token, user, isLoggedIn, login, logout } = useAuthStore();
  const { newSession } = useChatStore();
  const [email, setEmail] = useState('');
  const [password, setPassword] = useState('');
  const [fullName, setFullName] = useState('');
  const [isRegistering, setIsRegistering] = useState(false);
  const [isLoading, setIsLoading] = useState(false);
  const [isDocumentsExpanded, setIsDocumentsExpanded] = useState(true);
  const [isTablesExpanded, setIsTablesExpanded] = useState(true);
  const queryClient = useQueryClient();

  const { data: documents = [] } = useQuery<Document[]>({
    queryKey: ['documents'],
    queryFn: documentsApi.getDocuments,
    enabled: !!token,
  });

  const { data: tables = [] } = useQuery<TableSchema[]>({
    queryKey: ['tables'],
    queryFn: databaseApi.getTables,
    enabled: !!token,
  });

  const uploadMutation = useMutation({
    mutationFn: documentsApi.uploadDocument,
    onSuccess: () => {
      queryClient.invalidateQueries({ queryKey: ['documents'] });
    },
  });

  const deleteMutation = useMutation({
    mutationFn: documentsApi.deleteDocument,
    onSuccess: (_: any, id: string) => {
      queryClient.invalidateQueries({ queryKey: ['documents'] });
    },
  });

  const onSubmit = async (e: React.FormEvent) => {
    e.preventDefault();
    
    if (isRegistering && (!email || !password || !fullName)) {
      alert('Please enter all fields');
      return;
    } else if (!isRegistering && (!email || !password)) {
      alert('Please enter both email and password');
      return;
    }

    setIsLoading(true);
    try {
      if (isRegistering) {
        await authApi.register({ email, password, full_name: fullName });
        alert('Registration successful! Please check your email to verify your account.');
        setIsRegistering(false);
        setPassword('');
        // Keep email populated
      } else {
        await login(email, password);
      }
    } catch (error: any) {
      console.error('Auth error:', error);
      const errorMessage = error?.response?.data?.detail || error?.message || 'Authentication failed';
      alert(`Error: ${errorMessage}`);
    } finally {
      setIsLoading(false);
    }
  };

  const onDrop = (acceptedFiles: File[]) => {
    if (acceptedFiles[0]?.type === 'application/pdf') {
      uploadMutation.mutate(acceptedFiles[0]);
    }
  };

  const { getRootProps, getInputProps, isDragActive } = useDropzone({
    onDrop,
    accept: { 'application/pdf': ['.pdf'] },
    multiple: false,
  });

  if (!isLoggedIn) {
    return (
      <aside className="w-80 h-screen bg-slate-900 text-slate-300 p-6 border-r border-slate-800 flex flex-col justify-center">
        <div className="mb-8 text-center">
          <div className="w-16 h-16 bg-indigo-600 rounded-2xl mx-auto mb-4 flex items-center justify-center shadow-lg shadow-indigo-500/20">
            <User className="w-8 h-8 text-white" />
          </div>
          <h1 className="text-2xl font-bold text-white">Welcome</h1>
          <p className="text-slate-400 text-sm mt-2">{isRegistering ? 'Create an account to get started' : 'Sign in to access your workspace'}</p>
        </div>

        <form onSubmit={onSubmit} className="space-y-4">
          {isRegistering && (
            <div>
              <label className="block text-xs font-medium text-slate-400 mb-1.5 uppercase tracking-wider">Full Name</label>
              <input
                type="text"
                value={fullName}
                onChange={(e) => setFullName(e.target.value)}
                className="w-full p-3 bg-slate-800 border border-slate-700 rounded-xl focus:outline-none focus:ring-2 focus:ring-indigo-500 text-white placeholder-slate-500 transition-all"
                placeholder="John Doe"
              />
            </div>
          )}
          <div>
            <label className="block text-xs font-medium text-slate-400 mb-1.5 uppercase tracking-wider">Email</label>
            <input
              type="email"
              value={email}
              onChange={(e) => setEmail(e.target.value)}
              className="w-full p-3 bg-slate-800 border border-slate-700 rounded-xl focus:outline-none focus:ring-2 focus:ring-indigo-500 text-white placeholder-slate-500 transition-all"
              placeholder="name@company.com"
            />
          </div>
          <div>
            <label className="block text-xs font-medium text-slate-400 mb-1.5 uppercase tracking-wider">Password</label>
            <input
              type="password"
              value={password}
              onChange={(e) => setPassword(e.target.value)}
              className="w-full p-3 bg-slate-800 border border-slate-700 rounded-xl focus:outline-none focus:ring-2 focus:ring-indigo-500 text-white placeholder-slate-500 transition-all"
              placeholder="••••••••"
            />
          </div>
          <button
            type="submit"
            className="w-full bg-indigo-600 text-white py-3 rounded-xl hover:bg-indigo-500 disabled:opacity-50 disabled:cursor-not-allowed transition-all font-medium flex items-center justify-center gap-2 shadow-lg shadow-indigo-500/20"
            disabled={isLoading}
          >
            {isLoading ? (
              <div className="w-5 h-5 border-2 border-white/30 border-t-white rounded-full animate-spin" />
            ) : (
              <>
                {isRegistering ? <UserPlus className="w-4 h-4" /> : <LogIn className="w-4 h-4" />}
                <span>{isRegistering ? 'Create Account' : 'Sign In'}</span>
              </>
            )}
          </button>
          
          <button
            type="button"
            onClick={() => {
              setIsRegistering(!isRegistering);
              setPassword('');
            }}
            className="w-full text-sm text-slate-400 hover:text-white transition-colors text-center"
          >
            {isRegistering ? 'Already have an account? Sign in' : "Don't have an account? Register"}
          </button>
        </form>
      </aside>
    );
  }

  return (
    <aside className="w-80 h-screen bg-slate-900 text-slate-300 flex flex-col border-r border-slate-800">
      {/* User Profile */}
      <div className="p-4 border-b border-slate-800">
        <div className="flex items-center gap-3 mb-4">
          <div className="w-10 h-10 rounded-full bg-indigo-600 flex items-center justify-center text-white font-bold shadow-lg shadow-indigo-500/20">
            {user?.email?.[0].toUpperCase()}
          </div>
          <div className="flex-1 min-w-0">
            <p className="text-sm font-medium text-white truncate">{user?.email}</p>
            <p className="text-xs text-emerald-400 flex items-center gap-1">
              <span className="w-1.5 h-1.5 rounded-full bg-emerald-400" />
              Online
            </p>
          </div>
          <button
            onClick={logout}
            className="p-2 hover:bg-slate-800 rounded-lg text-slate-400 hover:text-white transition-colors"
            title="Logout"
          >
            <LogOut className="w-4 h-4" />
          </button>
        </div>

        <button
          onClick={newSession}
          className="w-full bg-indigo-600 text-white py-2.5 rounded-xl hover:bg-indigo-500 transition-all font-medium flex items-center justify-center gap-2 shadow-lg shadow-indigo-500/20 group"
        >
          <Plus className="w-4 h-4 group-hover:rotate-90 transition-transform" />
          <span>New Chat</span>
        </button>
      </div>

      <div className="flex-1 overflow-y-auto p-4 space-y-6 scrollbar-thin">
        {/* Document Library */}
        <section>
          <button
            className="w-full flex items-center justify-between text-xs font-semibold text-slate-500 uppercase tracking-wider mb-3 hover:text-slate-300 transition-colors"
            onClick={() => setIsDocumentsExpanded(!isDocumentsExpanded)}
          >
            <div className="flex items-center gap-2">
              <FileText className="w-4 h-4" />
              <span>Documents</span>
            </div>
            {isDocumentsExpanded ? <ChevronDown className="w-3 h-3" /> : <ChevronRight className="w-3 h-3" />}
          </button>

          <AnimatePresence>
            {isDocumentsExpanded && (
              <motion.div
                initial={{ height: 0, opacity: 0 }}
                animate={{ height: 'auto', opacity: 1 }}
                exit={{ height: 0, opacity: 0 }}
                className="overflow-hidden"
              >
                <div
                  {...getRootProps()}
                  className={clsx(
                    "border-2 border-dashed rounded-xl p-4 mb-3 cursor-pointer transition-all text-center",
                    isDragActive
                      ? "border-indigo-500 bg-indigo-500/10 text-indigo-400"
                      : "border-slate-700 hover:border-slate-600 hover:bg-slate-800/50 text-slate-500"
                  )}
                >
                  <input {...getInputProps()} />
                  <Upload className="w-6 h-6 mx-auto mb-2 opacity-50" />
                  <p className="text-xs">
                    {isDragActive ? "Drop PDF here" : "Upload PDF"}
                  </p>
                </div>

                {uploadMutation.isPending && (
                  <div className="text-xs text-indigo-400 mb-2 flex items-center gap-2">
                    <div className="w-3 h-3 border-2 border-current border-t-transparent rounded-full animate-spin" />
                    Uploading...
                  </div>
                )}

                <ul className="space-y-1">
                  {documents.map((doc: Document) => (
                    <li key={doc.id} className="group flex items-center justify-between p-2 rounded-lg hover:bg-slate-800 transition-colors text-sm">
                      <div className="flex items-center gap-2 min-w-0">
                        <FileText className="w-4 h-4 text-slate-500 group-hover:text-indigo-400 transition-colors flex-shrink-0" />
                        <span className="truncate text-slate-300 group-hover:text-white transition-colors">{doc.file_name}</span>
                      </div>
                      <button
                        onClick={() => deleteMutation.mutate(doc.id)}
                        className="opacity-0 group-hover:opacity-100 p-1.5 hover:bg-red-500/10 text-slate-500 hover:text-red-500 rounded-md transition-all"
                      >
                        <Trash2 className="w-3.5 h-3.5" />
                      </button>
                    </li>
                  ))}
                  {documents.length === 0 && (
                    <li className="text-xs text-slate-600 text-center py-2">No documents yet</li>
                  )}
                </ul>
              </motion.div>
            )}
          </AnimatePresence>
        </section>

        {/* Database Explorer */}
        <section>
          <button
            className="w-full flex items-center justify-between text-xs font-semibold text-slate-500 uppercase tracking-wider mb-3 hover:text-slate-300 transition-colors"
            onClick={() => setIsTablesExpanded(!isTablesExpanded)}
          >
            <div className="flex items-center gap-2">
              <Database className="w-4 h-4" />
              <span>Database</span>
            </div>
            {isTablesExpanded ? <ChevronDown className="w-3 h-3" /> : <ChevronRight className="w-3 h-3" />}
          </button>

          <AnimatePresence>
            {isTablesExpanded && (
              <motion.div
                initial={{ height: 0, opacity: 0 }}
                animate={{ height: 'auto', opacity: 1 }}
                exit={{ height: 0, opacity: 0 }}
                className="overflow-hidden space-y-2"
              >
                {tables.length === 0 ? (
                  <p className="text-xs text-slate-600 text-center py-2">No tables found</p>
                ) : (
                  tables.map((table: TableSchema) => (
                    <details key={table.name} className="group">
                      <summary className="flex items-center gap-2 p-2 rounded-lg hover:bg-slate-800 cursor-pointer text-sm transition-colors list-none">
                        <ChevronRight className="w-3.5 h-3.5 text-slate-500 group-open:rotate-90 transition-transform" />
                        <span className="text-slate-300 group-hover:text-white">{table.name}</span>
                      </summary>
                      <div className="pl-8 pr-2 py-2 text-xs text-slate-400 space-y-2">
                        <p className="italic opacity-75">{table.description}</p>
                        <div className="space-y-1">
                          {table.columns.map((col: string) => (
                            <div key={col} className="flex items-center gap-1.5">
                              <div className="w-1 h-1 rounded-full bg-indigo-500" />
                              <span className="font-mono text-slate-500">{col}</span>
                            </div>
                          ))}
                        </div>
                      </div>
                    </details>
                  ))
                )}
              </motion.div>
            )}
          </AnimatePresence>
        </section>
      </div>

      {/* Footer */}
      <div className="p-4 border-t border-slate-800">
        <button className="w-full flex items-center gap-2 p-2 rounded-lg text-slate-400 hover:text-white hover:bg-slate-800 transition-colors text-sm">
          <Settings className="w-4 h-4" />
          <span>Settings</span>
        </button>
      </div>
    </aside>
  );
};
