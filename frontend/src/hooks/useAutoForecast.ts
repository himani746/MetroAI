import { useEffect, useRef } from 'react';
import { useAuthStore } from '@/store/useAuthStore';
import { apiClient } from '@/services/api';
import { queryClient } from '@/services/queryClient';
import { queryKeys } from '@/services/queryKeys';

/**
 * Auto-triggers POST /ml/forecast for today when:
 *  - User is authenticated as admin or operator
 *  - No predictions exist in DB for today (GET /predictions/hourly returns 404)
 *
 * Runs once per session. On success, invalidates the predictions query
 * so useHourlyPredictions immediately refetches real model output.
 */
export function useAutoForecast() {
  const role = useAuthStore(s => s.role);
  const hasRun = useRef(false);

  useEffect(() => {
    if (hasRun.current) return;
    if (role !== 'admin' && role !== 'operator') return;

    hasRun.current = true;

    const today = new Date().toISOString().split('T')[0];

    // Check if predictions already exist for today
    apiClient.get('/predictions/hourly')
      .then(() => {
        // Predictions exist — just invalidate so the query refetches fresh data
        void queryClient.invalidateQueries({ queryKey: queryKeys.predictions.hourly() });
      })
      .catch(async (err: Error) => {
        // 404 means no predictions for today — trigger the ML forecast
        if (err.message.toLowerCase().includes('no predictions') ||
            err.message.toLowerCase().includes('404') ||
            err.message.toLowerCase().includes('not found')) {
          try {
            await apiClient.post('/ml/forecast', {
              target_date: today,
              event_impact_level: 0,
            });
            // Forecast generated — invalidate so predictions query fetches real data
            void queryClient.invalidateQueries({ queryKey: queryKeys.predictions.hourly() });
          } catch {
            // ML model not loaded or inference failed — demo data will show
          }
        }
      });
  }, [role]);
}
