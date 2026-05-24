import { motion, AnimatePresence } from 'framer-motion';
import { AlertCircle, AlertTriangle, Info, CheckCircle2, RefreshCw } from 'lucide-react';
import { cn } from '@/utils/cn';
import { useAlerts } from '@/hooks/useAlerts';
import type { AlertResponse, AlertSeverity, AlertType } from '@/types/alert.types';

const severityConfig: Record<AlertSeverity, {
  icon: React.ReactNode;
  bg: string;
  border: string;
  text: string;
  dot: string;
}> = {
  critical: {
    icon: <AlertCircle className="w-4 h-4 shrink-0" />,
    bg: 'bg-danger/8',
    border: 'border-l-danger',
    text: 'text-danger',
    dot: 'bg-danger animate-pulse',
  },
  warning: {
    icon: <AlertTriangle className="w-4 h-4 shrink-0" />,
    bg: 'bg-warning/8',
    border: 'border-l-warning',
    text: 'text-warning',
    dot: 'bg-warning',
  },
  info: {
    icon: <Info className="w-4 h-4 shrink-0" />,
    bg: 'bg-brand/8',
    border: 'border-l-brand',
    text: 'text-brand',
    dot: 'bg-brand',
  },
};

const typeLabels: Record<AlertType, string> = {
  peak_load:           'Peak Load',
  delay:               'Delay',
  service_disruption:  'Disruption',
  system:              'System',
};

function formatRelativeTime(iso: string): string {
  const diff = Date.now() - new Date(iso).getTime();
  const mins = Math.floor(diff / 60_000);
  if (mins < 1) return 'just now';
  if (mins < 60) return `${mins}m ago`;
  return `${Math.floor(mins / 60)}h ago`;
}

interface AlertItemProps {
  alert: AlertResponse;
}

function AlertItem({ alert }: AlertItemProps) {
  const cfg = severityConfig[alert.severity];

  return (
    <motion.div
      layout
      initial={{ opacity: 0, x: -8 }}
      animate={{ opacity: 1, x: 0 }}
      exit={{ opacity: 0, height: 0, marginBottom: 0 }}
      transition={{ duration: 0.25, ease: [0.16, 1, 0.3, 1] }}
      className={cn(
        'flex gap-3 p-3.5 rounded-xl border-l-[3px] border border-surface-border',
        cfg.bg,
        cfg.border
      )}
    >
      {/* Icon */}
      <span className={cn('mt-0.5', cfg.text)}>{cfg.icon}</span>

      {/* Content */}
      <div className="flex-1 min-w-0">
        <div className="flex items-center gap-2 mb-1 flex-wrap">
          <span className={cn(
            'text-2xs font-mono font-bold uppercase tracking-wider px-1.5 py-0.5 rounded',
            cfg.text,
            'bg-current/10'
          )}>
            {typeLabels[alert.type]}
          </span>
          {alert.station_name && (
            <span className="text-2xs font-mono text-ink-muted">
              {alert.station_name}
            </span>
          )}
        </div>
        <p className="text-sm text-ink-primary leading-snug">{alert.message}</p>
        <p className="text-2xs text-ink-muted mt-1.5 font-mono">
          {formatRelativeTime(alert.created_at)}
        </p>
      </div>
    </motion.div>
  );
}

function AlertsEmpty() {
  return (
    <div className="flex flex-col items-center justify-center py-10 text-center gap-3">
      <div className="w-10 h-10 rounded-full bg-brand/10 flex items-center justify-center">
        <CheckCircle2 className="w-5 h-5 text-brand" />
      </div>
      <div>
        <p className="text-sm font-medium text-ink-primary">All systems nominal</p>
        <p className="text-xs text-ink-muted mt-0.5">No active alerts on the Blue Line</p>
      </div>
    </div>
  );
}

export function AlertsPanel() {
  const { data: alerts = [], isLoading, isError, refetch, isFetching } = useAlerts();
  const activeAlerts = alerts.filter(a => !a.is_resolved);

  return (
    <div className="card p-5 flex flex-col h-full">
      {/* Header */}
      <div className="flex items-center justify-between mb-4">
        <div className="flex items-center gap-2.5">
          <h2 className="font-display font-bold text-base text-ink-primary">Active Alerts</h2>
          {activeAlerts.length > 0 && (
            <span className="flex items-center gap-1.5 text-2xs font-mono font-bold uppercase px-2 py-0.5 rounded-full bg-danger/10 text-danger">
              <span className="w-1.5 h-1.5 rounded-full bg-danger animate-pulse" />
              {activeAlerts.length}
            </span>
          )}
        </div>
        <button
          onClick={() => void refetch()}
          disabled={isFetching}
          className="p-1.5 rounded-lg text-ink-muted hover:text-ink-primary hover:bg-surface-base transition-colors disabled:opacity-50"
          aria-label="Refresh alerts"
        >
          <RefreshCw className={cn('w-3.5 h-3.5', isFetching && 'animate-spin')} />
        </button>
      </div>

      {/* Content */}
      <div className="flex-1 scroll-area overflow-y-auto">
        {isLoading ? (
          <div className="flex flex-col gap-2">
            {[1, 2, 3].map(i => (
              <div key={i} className="skeleton h-20 w-full rounded-xl" />
            ))}
          </div>
        ) : isError ? (
          <div className="flex flex-col items-center gap-2 py-8 text-center">
            <AlertCircle className="w-8 h-8 text-danger/60" />
            <p className="text-sm text-ink-muted">Failed to load alerts</p>
          </div>
        ) : (
          <div className="flex flex-col gap-2">
            <AnimatePresence mode="popLayout">
              {activeAlerts.length === 0 ? (
                <AlertsEmpty />
              ) : (
                activeAlerts.map(alert => (
                  <AlertItem key={alert.id} alert={alert} />
                ))
              )}
            </AnimatePresence>
          </div>
        )}
      </div>
    </div>
  );
}
