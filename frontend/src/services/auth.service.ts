import { apiClient } from './api';
import type { AuthTokenPayload, LoginCredentials } from '@/types/auth.types';

export const authService = {
  login: async (credentials: LoginCredentials): Promise<AuthTokenPayload> => {
    const { data } = await apiClient.post<AuthTokenPayload>('/auth/login', credentials);
    return data;
  },
};
