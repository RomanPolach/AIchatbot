import { create } from 'zustand';
import { ChatContentItem } from '@/types/api';
import { v4 as uuidv4 } from 'uuid';

type MessageRole = 'user' | 'assistant';
type MessageContent = string | ChatContentItem[];

interface Message {
  id: string;
  role: MessageRole;
  content: MessageContent;
}

interface ChatState {
  messages: Message[];
  sessionId: string;
  addUserMessage: (content: string) => void;
  addAssistantMessage: (content: MessageContent) => void;
  clear: () => void;
  newSession: () => void;
}

export const useChatStore = create<ChatState>((set: any, get: any) => ({
  messages: [],
  sessionId: typeof window !== 'undefined' ? localStorage.getItem('sessionId') || uuidv4() : uuidv4(),

  addUserMessage: (content: string) => {
    set((state: any) => ({
      messages: [...state.messages, { id: uuidv4(), role: 'user' as const, content }],
    }));
  },

  addAssistantMessage: (content: MessageContent) => {
    set((state: any) => ({
      messages: [...state.messages, { id: uuidv4(), role: 'assistant' as const, content }],
    }));
  },

  clear: () => {
    set({ messages: [] });
  },

  newSession: () => {
    const newId = uuidv4();
    localStorage.setItem('sessionId', newId);
    set({ messages: [], sessionId: newId });
  },
}));
