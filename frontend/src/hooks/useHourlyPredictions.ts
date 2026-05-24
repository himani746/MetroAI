import { useQuery } from '@tanstack/react-query';
import { queryKeys } from '@/services/queryKeys';
import { predictionsService } from '@/services/predictions.service';
import { PREDICTIONS_STALE_TIME } from '@/utils/constants';
import type { HourlyPrediction } from '@/types/prediction.types';
import { useAuthStore } from '@/store/useAuthStore';

/** Matches GET /predictions/hourly contract exactly — operational hours 6–23 */
const DEMO_PREDICTIONS: HourlyPrediction[] = [
  { id: 1,  prediction_date: '2025-01-15', hour: 6,  predicted_passengers: 1594,  predicted_headway_minutes: 15, event_impact_level: 0, model_version: 'v3', created_at: '2025-01-15T05:00:00Z' },
  { id: 2,  prediction_date: '2025-01-15', hour: 7,  predicted_passengers: 3987,  predicted_headway_minutes: 15, event_impact_level: 0, model_version: 'v3', created_at: '2025-01-15T05:00:00Z' },
  { id: 3,  prediction_date: '2025-01-15', hour: 8,  predicted_passengers: 10366, predicted_headway_minutes: 6,  event_impact_level: 0, model_version: 'v3', created_at: '2025-01-15T05:00:00Z' },
  { id: 4,  prediction_date: '2025-01-15', hour: 9,  predicted_passengers: 11042, predicted_headway_minutes: 6,  event_impact_level: 0, model_version: 'v3', created_at: '2025-01-15T05:00:00Z' },
  { id: 5,  prediction_date: '2025-01-15', hour: 10, predicted_passengers: 9218,  predicted_headway_minutes: 6,  event_impact_level: 0, model_version: 'v3', created_at: '2025-01-15T05:00:00Z' },
  { id: 6,  prediction_date: '2025-01-15', hour: 11, predicted_passengers: 7143,  predicted_headway_minutes: 10, event_impact_level: 0, model_version: 'v3', created_at: '2025-01-15T05:00:00Z' },
  { id: 7,  prediction_date: '2025-01-15', hour: 12, predicted_passengers: 6892,  predicted_headway_minutes: 10, event_impact_level: 0, model_version: 'v3', created_at: '2025-01-15T05:00:00Z' },
  { id: 8,  prediction_date: '2025-01-15', hour: 13, predicted_passengers: 6501,  predicted_headway_minutes: 10, event_impact_level: 0, model_version: 'v3', created_at: '2025-01-15T05:00:00Z' },
  { id: 9,  prediction_date: '2025-01-15', hour: 14, predicted_passengers: 5874,  predicted_headway_minutes: 10, event_impact_level: 0, model_version: 'v3', created_at: '2025-01-15T05:00:00Z' },
  { id: 10, prediction_date: '2025-01-15', hour: 15, predicted_passengers: 7229,  predicted_headway_minutes: 10, event_impact_level: 0, model_version: 'v3', created_at: '2025-01-15T05:00:00Z' },
  { id: 11, prediction_date: '2025-01-15', hour: 16, predicted_passengers: 9467,  predicted_headway_minutes: 6,  event_impact_level: 0, model_version: 'v3', created_at: '2025-01-15T05:00:00Z' },
  { id: 12, prediction_date: '2025-01-15', hour: 17, predicted_passengers: 10891, predicted_headway_minutes: 6,  event_impact_level: 0, model_version: 'v3', created_at: '2025-01-15T05:00:00Z' },
  { id: 13, prediction_date: '2025-01-15', hour: 18, predicted_passengers: 11163, predicted_headway_minutes: 6,  event_impact_level: 0, model_version: 'v3', created_at: '2025-01-15T05:00:00Z' },
  { id: 14, prediction_date: '2025-01-15', hour: 19, predicted_passengers: 9732,  predicted_headway_minutes: 6,  event_impact_level: 0, model_version: 'v3', created_at: '2025-01-15T05:00:00Z' },
  { id: 15, prediction_date: '2025-01-15', hour: 20, predicted_passengers: 7115,  predicted_headway_minutes: 10, event_impact_level: 0, model_version: 'v3', created_at: '2025-01-15T05:00:00Z' },
  { id: 16, prediction_date: '2025-01-15', hour: 21, predicted_passengers: 4389,  predicted_headway_minutes: 15, event_impact_level: 0, model_version: 'v3', created_at: '2025-01-15T05:00:00Z' },
  { id: 17, prediction_date: '2025-01-15', hour: 22, predicted_passengers: 2187,  predicted_headway_minutes: 15, event_impact_level: 0, model_version: 'v3', created_at: '2025-01-15T05:00:00Z' },
  { id: 18, prediction_date: '2025-01-15', hour: 23, predicted_passengers: 891,   predicted_headway_minutes: 15, event_impact_level: 0, model_version: 'v3', created_at: '2025-01-15T05:00:00Z' },
];

export function useHourlyPredictions(date?: string) {
  const role = useAuthStore(s => s.role);
  const canFetch = role === 'admin' || role === 'operator';

  return useQuery({
    queryKey: queryKeys.predictions.hourly(date),
    queryFn: () => predictionsService.getHourly(date),
    enabled: canFetch,
    // placeholderData shows during loading only — replaced immediately by real data or kept on error
    placeholderData: DEMO_PREDICTIONS,
    staleTime: PREDICTIONS_STALE_TIME,
    // On 404 (no predictions for today), return empty so the chart triggers auto-forecast
    throwOnError: false,
    retry: false,
  });
}
