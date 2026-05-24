import { apiClient } from './api';

export interface ApproveHeadwayResponse {
  success: boolean;
  headway_minutes: number;
  trains_required: number;
  applied_at: string;
  applied_by: string;
}

export const adminService = {
  approveHeadway: async (headway_minutes: number, trains_required: number, reason?: string): Promise<ApproveHeadwayResponse> => {
    const { data } = await apiClient.post<ApproveHeadwayResponse>('/admin/approve-headway', { headway_minutes, trains_required, reason });
    return data;
  },
};
