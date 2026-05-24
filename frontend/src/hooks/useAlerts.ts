import { useQuery } from '@tanstack/react-query';
import { queryKeys } from '@/services/queryKeys';
import { alertsService } from '@/services/alerts.service';
import type { AlertResponse } from '@/types/alert.types';

/** Matches GET /alerts contract exactly */
const DEMO_ALERTS: AlertResponse[] = [
  {
    id: 1,
    type: 'peak_load',
    severity: 'critical',
    message: 'Passenger load exceeding capacity at M.G Road. Immediate frequency increase recommended.',
    station_id: 14,
    station_name: 'M.G Road',
    is_resolved: false,
    resolved_at: null,
    created_at: '2025-01-15T08:45:00Z',
  },
  {
    id: 2,
    type: 'peak_load',
    severity: 'warning',
    message: 'High passenger demand predicted at Edapally between 08:00–10:00.',
    station_id: 8,
    station_name: 'Edapally',
    is_resolved: false,
    resolved_at: null,
    created_at: '2025-01-15T07:45:00Z',
  },
  {
    id: 3,
    type: 'delay',
    severity: 'info',
    message: 'KM-204 running 3 minutes behind schedule. No action required.',
    station_id: 19,
    station_name: 'Vyttila',
    is_resolved: false,
    resolved_at: null,
    created_at: '2025-01-15T09:10:00Z',
  },
];

export function useAlerts() {
  return useQuery({
    queryKey: queryKeys.alerts.active,
    queryFn: () => alertsService.getAll({ is_resolved: false }),
    placeholderData: DEMO_ALERTS,
    refetchInterval: 30_000,
  });
}
