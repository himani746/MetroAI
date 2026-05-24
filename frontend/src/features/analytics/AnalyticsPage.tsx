import { motion } from 'framer-motion';
import { Brain, TrendingUp, Clock, Users, BarChart3 } from 'lucide-react';
import { PageWrapper, PageHeader } from '@/components/layout/PageWrapper';
import { useHourlyPredictions } from '@/hooks/useHourlyPredictions';
import { useLiveTrains } from '@/hooks/useLiveTrains';
import { getDemandStatus } from '@/types/prediction.types';
import { formatHour } from '@/utils/formatters';

const rowVariants = {
  hidden: { opacity: 0, y: 16 },
  show:   { opacity: 1, y: 0, transition: { duration: 0.35, ease: [0.16, 1, 0.3, 1] as const } },
};

const containerVariants = {
  hidden: {},
  show: { transition: { staggerChildren: 0.07 } },
};

function StatCard({ label, value, unit, icon, accent = false }: {
  label: string; value: string | number; unit?: string; icon: React.ReactNode; accent?: boolean;
}) {
  return (
    <div className={`card p-5 flex flex-col gap-3 border ${accent ? 'border-danger/30 bg-danger/5' : 'border-surface-border'}`}>
      <div className="flex items-start justify-between">
        <p className="data-label">{label}</p>
        <span className="w-8 h-8 rounded-lg bg-surface-base flex items-center justify-center text-ink-muted">
          {icon}
        </span>
      </div>
      <div className="flex items-end gap-1.5">
        <span className="font-display font-bold text-3xl text-ink-primary tabular-nums leading-none">{value}</span>
        {unit && <span className="text-sm font-medium text-ink-muted mb-0.5">{unit}</span>}
      </div>
    </div>
  );
}

function HeadwayTable() {
  const { data: predictions = [], isLoading } = useHourlyPredictions();

  if (isLoading) {
    return (
      <div className="flex flex-col gap-2">
        {Array.from({ length: 6 }).map((_, i) => (
          <div key={i} className="skeleton h-10 w-full rounded-xl" />
        ))}
      </div>
    );
  }

  return (
    <div className="overflow-x-auto">
      <table className="w-full text-sm">
        <thead>
          <tr className="border-b border-surface-border">
            {['Hour', 'Passengers', 'Headway', 'Status', 'Event Impact'].map(h => (
              <th key={h} className="data-label text-left pb-3 pr-4 font-medium">{h}</th>
            ))}
          </tr>
        </thead>
        <tbody>
          {predictions.map(p => {
            const status = getDemandStatus(p.predicted_headway_minutes);
            const statusColor = status === 'PEAK' ? 'text-danger' : status === 'NORMAL' ? 'text-brand' : 'text-ink-muted';
            const statusBg   = status === 'PEAK' ? 'bg-danger/10' : status === 'NORMAL' ? 'bg-brand/10' : 'bg-surface-base';
            return (
              <tr key={p.hour} className="border-b border-surface-border/50 hover:bg-surface-base/50 transition-colors">
                <td className="py-2.5 pr-4 font-mono text-xs text-ink-secondary">{formatHour(p.hour)}</td>
                <td className="py-2.5 pr-4 font-mono font-semibold text-ink-primary tabular-nums">
                  {p.predicted_passengers.toLocaleString()}
                </td>
                <td className="py-2.5 pr-4 font-mono font-semibold text-ink-primary tabular-nums">
                  {p.predicted_headway_minutes} min
                </td>
                <td className="py-2.5 pr-4">
                  <span className={`text-2xs font-mono font-bold uppercase tracking-wider px-2 py-0.5 rounded ${statusColor} ${statusBg}`}>
                    {status}
                  </span>
                </td>
                <td className="py-2.5 font-mono text-xs text-ink-muted">
                  {p.event_impact_level > 0
                    ? <span className="text-warning font-semibold">L{p.event_impact_level}</span>
                    : '—'
                  }
                </td>
              </tr>
            );
          })}
        </tbody>
      </table>
    </div>
  );
}

export default function AnalyticsPage() {
  const { data: predictions = [], isLoading: predsLoading } = useHourlyPredictions();
  const { data: trains = [] } = useLiveTrains();

  const totalPax      = predictions.reduce((s, p) => s + p.predicted_passengers, 0);
  const peakHours     = predictions.filter(p => getDemandStatus(p.predicted_headway_minutes) === 'PEAK');
  const minHeadway    = predictions.length ? Math.min(...predictions.map(p => p.predicted_headway_minutes)) : 0;
  const activeTrains  = trains.filter(t => t.status !== 'out_of_service').length;
  const modelVersion  = predictions[0]?.model_version ?? 'v3';

  return (
    <PageWrapper>
      <PageHeader
        title="AI Insights"
        subtitle={`LSTM model ${modelVersion} · Blue Line demand analysis`}
      />

      <motion.div
        variants={containerVariants}
        initial="hidden"
        animate="show"
        className="flex flex-col gap-5"
      >
        {/* KPI row */}
        <motion.div variants={rowVariants} className="grid grid-cols-2 lg:grid-cols-4 gap-3">
          <StatCard
            label="Total Predicted Today"
            value={predsLoading ? '—' : (totalPax / 1000).toFixed(1)}
            unit="k pax"
            icon={<Users className="w-4 h-4" />}
          />
          <StatCard
            label="Peak Hours"
            value={predsLoading ? '—' : peakHours.length}
            unit="hrs"
            icon={<TrendingUp className="w-4 h-4" />}
            accent={peakHours.length > 4}
          />
          <StatCard
            label="Min Headway"
            value={predsLoading ? '—' : minHeadway}
            unit="min"
            icon={<Clock className="w-4 h-4" />}
            accent={minHeadway <= 5}
          />
          <StatCard
            label="Active Trains"
            value={activeTrains}
            unit="/ 6"
            icon={<BarChart3 className="w-4 h-4" />}
          />
        </motion.div>

        {/* Hourly breakdown table */}
        <motion.div variants={rowVariants} className="card p-5">
          <div className="flex items-center gap-2.5 mb-5">
            <div className="w-8 h-8 rounded-lg bg-brand/10 flex items-center justify-center">
              <Brain className="w-4 h-4 text-brand" />
            </div>
            <div>
              <h2 className="font-display font-bold text-base text-ink-primary">Hourly Forecast Breakdown</h2>
              <p className="text-xs text-ink-muted">
                {predictions[0]?.prediction_date ?? 'Today'} · Operational hours 06:00–23:00
              </p>
            </div>
          </div>
          <HeadwayTable />
        </motion.div>

        {/* Peak hours highlight */}
        {peakHours.length > 0 && (
          <motion.div variants={rowVariants} className="card p-5 border border-danger/20 bg-danger/5">
            <h2 className="font-display font-bold text-base text-ink-primary mb-3">
              Peak Hours Today
            </h2>
            <div className="flex flex-wrap gap-2">
              {peakHours.map(p => (
                <div
                  key={p.hour}
                  className="flex flex-col items-center gap-1 bg-surface-raised border border-danger/20 rounded-xl px-4 py-3"
                >
                  <span className="font-mono font-bold text-sm text-danger">{formatHour(p.hour)}</span>
                  <span className="text-2xs font-mono text-ink-muted tabular-nums">
                    {p.predicted_passengers.toLocaleString()} pax
                  </span>
                  <span className="text-2xs font-mono text-ink-muted">
                    {p.predicted_headway_minutes} min
                  </span>
                </div>
              ))}
            </div>
          </motion.div>
        )}
      </motion.div>
    </PageWrapper>
  );
}
