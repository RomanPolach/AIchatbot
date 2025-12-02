export interface UserRegister {
  email: string;
  password: string;
  full_name: string;
}

export interface UserResponse {
  id: number;
  email: string;
  full_name: string | null;
  is_active: boolean;
  created_at: string | null;
}

export interface UserLogin {
  email: string;
  password: string;
}

export interface LoginResponse {
  access_token: string;
  token_type: string;
}

export interface ChatRequest {
  query: string;
  session_id?: string;
}

export interface ChatContentItem {
  type: 'text' | 'image';
  text?: string;
  data?: string; // base64 for image
}

export interface ChatResponse {
  answer: string | ChatContentItem[];
}

export interface Document {
  id: string;
  file_name: string;
}

export interface TableSchema {
  name: string;
  description: string;
  columns: string[];
}

export interface UploadResponse {
  file_name: string;
}
