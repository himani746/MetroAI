import axios, { type AxiosError } from 'axios';
import { useAuthStore } from '@/store/useAuthStore';

const BASE_URL = import.meta.env.VITE_API_BASE_URL ?? 'http://localhost:8000';

export const apiClient = axios.create({
  baseURL: `${BASE_URL}/api/v1`,
  headers: { 'Content-Type': 'application/json' },
  timeout: 15_000,
});

// Attach JWT on every request
apiClient.interceptors.request.use((config) => {
  const token = useAuthStore.getState().token;
  if (token) {
    config.headers.Authorization = `Bearer ${token}`;
  }
  return config;
});

// Structured error handling — never expose stack traces
apiClient.interceptors.response.use(
  (response) => response,
  (error: AxiosError) => {
    if (error.response?.status === 401) {
      useAuthStore.getState().clearAuth();
    }
    // Backend wraps errors as { success: false, error: string | list }
    // FastAPI default validation errors use { detail: ... }
    const data = error.response?.data as { error?: string; detail?: string } | undefined;
    const message =
      (typeof data?.error === 'string' ? data.error : undefined) ??
      (typeof data?.detail === 'string' ? data.detail : undefined) ??
      error.message ??
      'An unexpected error occurred.';
    return Promise.reject(new Error(message));
  }
);
