import { apiClient } from './api';
import type { JourneyRequest, JourneyResult } from '@/types/journey.types';

export const journeyService = {
  plan: async (req: JourneyRequest): Promise<JourneyResult> => {
    const { data } = await apiClient.post<JourneyResult>('/journey/plan', req);
    return data;
  },
};
