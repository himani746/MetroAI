import { apiClient } from './api';
import type { HourlyPrediction } from '@/types/prediction.types';

export const predictionsService = {
  getHourly: async (prediction_date?: string): Promise<HourlyPrediction[]> => {
    const params = prediction_date ? { prediction_date } : {};
    const { data } = await apiClient.get<HourlyPrediction[]>('/predictions/hourly', { params });
    return data;
  },
};
