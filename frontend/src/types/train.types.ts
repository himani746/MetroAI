export type TrainDirection = 'aluva' | 'tripunithura';
export type TrainStatus = 'moving' | 'at_station' | 'out_of_service';
export type OccupancyLevel = 'low' | 'moderate' | 'high' | 'overcrowded';

/** Matches GET /trains/live response item exactly */
export interface LiveTrain {
  train_id: string;        // e.g. "KM-101"
  station: string | null;  // current station name, null if between stations
  direction: TrainDirection;
  occupancy: number;       // 0–100 percentage
  status: TrainStatus;
}

export function getOccupancyLevel(pct: number): OccupancyLevel {
  if (pct < 40) return 'low';
  if (pct < 65) return 'moderate';
  if (pct < 85) return 'high';
  return 'overcrowded';
}

export function formatDirection(direction: TrainDirection): string {
  return direction === 'tripunithura' ? '→ Tripunithura' : '→ Aluva';
}
