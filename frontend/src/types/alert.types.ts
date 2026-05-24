export type AlertSeverity = 'info' | 'warning' | 'critical';
export type AlertType = 'peak_load' | 'delay' | 'service_disruption' | 'system';

/** Matches GET /alerts response item exactly */
export interface AlertResponse {
  id: number;
  type: AlertType;
  severity: AlertSeverity;
  message: string;
  station_id: number | null;
  station_name: string | null;
  is_resolved: boolean;
  resolved_at: string | null;
  created_at: string;
}
