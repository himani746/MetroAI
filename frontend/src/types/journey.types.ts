export interface JourneyRequest {
  from_station: string;
  to_station: string;
}

/** Matches POST /journey/plan response exactly */
export interface JourneyResult {
  from_station: string;
  to_station: string;
  stops: number;
  duration_minutes: number;
  fare_inr: number;
  intermediate_stations: string[];
  direction: 'aluva' | 'tripunithura';
}
