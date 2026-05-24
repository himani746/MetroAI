import { apiClient } from './api';
import type { LiveTrain } from '@/types/train.types';

export const trainsService = {
  getLive: async (): Promise<LiveTrain[]> => {
    const { data } = await apiClient.get<LiveTrain[]>('/trains/live');
    return data;
  },
};
