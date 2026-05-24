import { apiClient } from './api';
import type { AlertResponse, AlertSeverity } from '@/types/alert.types';

export const alertsService = {
  getAll: async (params?: { is_resolved?: boolean; severity?: AlertSeverity }): Promise<AlertResponse[]> => {
    const { data } = await apiClient.get<AlertResponse[]>('/alerts', { params });
    return data;
  },
};
