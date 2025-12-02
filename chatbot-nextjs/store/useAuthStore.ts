import { create } from 'zustand';
import { persist, createJSONStorage } from 'zustand/middleware';
import { LoginResponse } from '@/types/api';
import { authApi } from '@/lib/api';

interface AuthState {
  token: string | null;
  user: { email: string } | null;
  isLoggedIn: boolean;
  login: (email: string, password: string) => Promise<boolean>;
  logout: () => void;
}

export const useAuthStore = create<AuthState>()(
  persist(
    (set) => ({
      token: null,
      user: null,
      isLoggedIn: false,

      login: async (email: string, password: string) => {
        try {
          console.log('🔥 LOGIN BUTTON CLICKED!');
          console.log('📧 Email:', email);
          
          const response: LoginResponse = await authApi.login({ email, password });
          console.log('✅ Login successful:', response);
          
          // No need to manually set localStorage, persist middleware handles it
          set({
            token: response.access_token,
            user: { email },
            isLoggedIn: true,
          });
          return true;
        } catch (error: any) {
          console.error('💥 LOGIN FAILED - AxiosError Details:', error);
          
          const errorMessage = error?.response?.data?.detail || error?.message || 'Login failed';
          alert(`Login failed: ${errorMessage}`);
          return false;
        }
      },

      logout: () => {
        // Persist middleware will automatically clear storage when state updates
        set({
          token: null,
          user: null,
          isLoggedIn: false,
        });
        // But we might want to manually clear strictly to be safe or if other keys exist
        localStorage.removeItem('auth-storage');
        localStorage.removeItem('token'); // Clear legacy token if present
      },
    }),
    {
      name: 'auth-storage', // unique name for localStorage key
      storage: createJSONStorage(() => localStorage), // verify storage type
    }
  )
);
