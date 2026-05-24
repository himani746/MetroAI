import { useQuery } from '@tanstack/react-query';
import { queryKeys } from '@/services/queryKeys';
import { trainsService } from '@/services/trains.service';
import { TRAINS_REFETCH_INTERVAL } from '@/utils/constants';
import type { LiveTrain } from '@/types/train.types';

/** Matches GET /trains/live contract exactly */
const DEMO_TRAINS: LiveTrain[] = [
  { train_id: 'KM-101', station: 'Aluva',              direction: 'tripunithura', occupancy: 45,  status: 'at_station' },
  { train_id: 'KM-103', station: 'Edapally',           direction: 'tripunithura', occupancy: 62,  status: 'moving'     },
  { train_id: 'KM-105', station: 'M.G Road',           direction: 'tripunithura', occupancy: 89,  status: 'at_station' },
  { train_id: 'KM-202', station: 'Tripunithura Terminal', direction: 'aluva',     occupancy: 55,  status: 'at_station' },
  { train_id: 'KM-204', station: 'Vyttila',            direction: 'aluva',        occupancy: 41,  status: 'moving'     },
  { train_id: 'KM-206', station: 'Kaloor',             direction: 'aluva',        occupancy: 73,  status: 'at_station' },
];

export function useLiveTrains() {
  return useQuery({
    queryKey: queryKeys.trains.live,
    queryFn: trainsService.getLive,
    refetchInterval: TRAINS_REFETCH_INTERVAL,
    placeholderData: DEMO_TRAINS,
  });
}
