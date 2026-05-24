import { useQuery } from '@tanstack/react-query';
import { queryKeys } from '@/services/queryKeys';
import { stationsService } from '@/services/stations.service';
import { BLUE_LINE_STATIONS } from '@/utils/constants';
import type { Station } from '@/types/station.types';

/** Fallback matching GET /stations contract exactly */
const FALLBACK_STATIONS: Station[] = BLUE_LINE_STATIONS.map((name, i) => ({
  id: i + 1,
  name,
  latitude: 10.1004 - i * 0.003,
  longitude: 76.3519 - i * 0.001,
  sequence_order: i,
  is_active: true,
  created_at: '2025-01-15T08:30:00Z',
}));

export function useStations() {
  return useQuery({
    queryKey: queryKeys.stations.all,
    queryFn: stationsService.getAll,
    placeholderData: FALLBACK_STATIONS,
    staleTime: Infinity,
  });
}
