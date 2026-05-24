import { create } from 'zustand';
import { persist } from 'zustand/middleware';
import type { UserRole } from '@/types/auth.types';

interface AuthState {
  token: string | null;
  role: UserRole | null;
  isAuthenticated: boolean;
  setAuth: (token: string, role: UserRole) => void;
  clearAuth: () => void;
}

export const useAuthStore = create<AuthState>()(
  persist(
    (set) => ({
      token: null,
      role: null,
      isAuthenticated: false,
      setAuth: (token, role) => set({ token, role, isAuthenticated: true }),
      clearAuth: () => set({ token: null, role: null, isAuthenticated: false }),
    }),
    {
      name: 'kochi-metro-auth',
      partialize: (state) => ({ token: state.token, role: state.role }),
      onRehydrateStorage: () => (state) => {
        // Use set via the store instance after rehydration to trigger reactivity
        if (state?.token) {
          useAuthStore.setState({ isAuthenticated: true });
        }
      },
    }
  )
);
