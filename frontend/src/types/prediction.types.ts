export type DemandStatus = 'PEAK' | 'NORMAL' | 'LOW';

/** Matches GET /predictions/hourly response item exactly */
export interface HourlyPrediction {
  id: number;
  prediction_date: string;           // ISO 8601 date
  hour: number;                      // 6–23
  predicted_passengers: number;
  predicted_headway_minutes: number;
  event_impact_level: number;        // 0–5
  model_version: string;             // e.g. "v3"
  created_at: string;
}

/** Matches POST /ml/forecast hourly item exactly */
export interface ForecastHourly {
  hour: number;
  predicted_passengers: number;
  predicted_headway_minutes: number;
  trains_required: number;
  status: DemandStatus;
  event_impact_level: number;
}

export function getDemandStatus(headway: number): DemandStatus {
  if (headway <= 5) return 'PEAK';
  if (headway <= 10) return 'NORMAL';
  return 'LOW';
}
