import axios from 'axios';
import { UserLogin, UserRegister, LoginResponse, UserResponse, ChatRequest, ChatResponse, Document, TableSchema, UploadResponse } from '@/types/api';
import { useAuthStore } from '@/store/useAuthStore';

const API_BASE_URL = process.env.NEXT_PUBLIC_API_BASE_URL;

const api = axios.create({
  baseURL: API_BASE_URL,
  headers: {
    'Content-Type': 'application/json',
  },
  withCredentials: false,
});

// Add token to requests if available
api.interceptors.request.use((config: any) => {
  // Access token from the Zustand store's persisted state
  const state = useAuthStore.getState();
  const token = state.token;
  
  if (token) {
    config.headers.Authorization = `Bearer ${token}`;
  }
  return config;
});

// Add response interceptor to handle 401s
api.interceptors.response.use(
  (response) => response,
  (error) => {
    if (error.response?.status === 401) {
      // Token expired or invalid - logout user
      useAuthStore.getState().logout();
    }
    return Promise.reject(error);
  }
);

export const authApi = {
  login: async (data: UserLogin): Promise<LoginResponse> => {
    const response = await api.post('/api/v1/login', data);
    return response.data;
  },
  register: async (data: UserRegister): Promise<UserResponse> => {
    const response = await api.post('/api/v1/register', data);
    return response.data;
  },
};

export const chatApi = {
  chat: async (data: ChatRequest): Promise<ChatResponse> => {
    const response = await api.post('/api/v1/chat', data);
    return response.data;
  },
};

export const documentsApi = {
  getDocuments: async (): Promise<Document[]> => {
    const response = await api.get('/api/v1/documents');
    return response.data;
  },
  deleteDocument: async (id: string): Promise<void> => {
    await api.delete(`/api/v1/documents/${id}`);
  },
  uploadDocument: async (file: File): Promise<UploadResponse> => {
    const formData = new FormData();
    formData.append('file', file);
    const response = await api.post('/api/v1/documents/upload', formData, {
      headers: {
        'Content-Type': 'multipart/form-data',
      },
    });
    return response.data;
  },
};

export const databaseApi = {
  getTables: async (): Promise<TableSchema[]> => {
    const response = await api.get('/api/v1/database/tables');
    return response.data;
  },
};
