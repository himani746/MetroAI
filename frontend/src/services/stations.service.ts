import { apiClient } from './api';
import type { Station } from '@/types/station.types';

export const stationsService = {
  getAll: async (): Promise<Station[]> => {
    const { data } = await apiClient.get<Station[]>('/stations');
    return data;
  },
};
