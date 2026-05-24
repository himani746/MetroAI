import {
  AreaChart,
  Area,
  XAxis,
  YAxis,
  CartesianGrid,
  Tooltip,
  ReferenceLine,
  ResponsiveContainer,
} from 'recharts';
import { motion } from 'framer-motion';
import { Brain, TrendingUp } from 'lucide-react';
import { useHourlyPredictions } from '@/hooks/useHourlyPredictions';
import type { HourlyPrediction, DemandStatus } from '@/types/prediction.types';
import { getDemandStatus } from '@/types/prediction.types';

// ─── Helpers ──────────────────────────────────────────────────
function formatHourLabel(hour: number): string {
  if (hour === 0) return '12a';
  if (hour === 12) return '12p';
  return hour < 12 ? `${hour}a` : `${hour - 12}p`;
}

function formatPassengers(n: number): string {
  if (n >= 1000) return `${(n / 1000).toFixed(1)}k`;
  return String(n);
}

const statusColor: Record<DemandStatus, string> = {
  PEAK:   '#dc2626',
  NORMAL: '#5E6C5B',
  LOW:    '#686867',
};

// ─── Custom Tooltip ───────────────────────────────────────────
interface TooltipPayloadItem {
  value: number;
  payload: HourlyPrediction;
}

interface CustomTooltipProps {
  active?: boolean;
  payload?: TooltipPayloadItem[];
  label?: number;
}

function CustomTooltip({ active, payload }: CustomTooltipProps) {
  if (!active || !payload?.length) return null;
  const d = payload[0].payload as HourlyPrediction;
  const status = getDemandStatus(d.predicted_headway_minutes);

  return (
    <div className="bg-surface-overlay border border-surface-border rounded-xl shadow-card-md p-3 min-w-[160px]">
      <p className="data-label mb-2">{formatHourLabel(d.hour)} — {formatHourLabel(d.hour + 1)}</p>
      <div className="flex flex-col gap-1.5">
        <div className="flex justify-between items-center gap-4">
          <span className="text-xs text-ink-muted">Passengers</span>
          <span className="text-sm font-mono font-bold text-ink-primary tabular-nums">
            {d.predicted_passengers.toLocaleString()}
          </span>
        </div>
        <div className="flex justify-between items-center gap-4">
          <span className="text-xs text-ink-muted">Headway</span>
          <span className="text-sm font-mono font-bold text-ink-primary tabular-nums">
            {d.predicted_headway_minutes} min
          </span>
        </div>
        <div className="flex justify-between items-center gap-4">
          <span className="text-xs text-ink-muted">Status</span>
          <span
            className="text-2xs font-mono font-bold uppercase tracking-wider px-1.5 py-0.5 rounded"
            style={{ color: statusColor[status], backgroundColor: `${statusColor[status]}18` }}
          >
            {status}
          </span>
        </div>
        {d.event_impact_level > 0 && (
          <div className="flex justify-between items-center gap-4">
            <span className="text-xs text-ink-muted">Event</span>
            <span className="text-2xs font-mono font-bold text-warning">
              L{d.event_impact_level}
            </span>
          </div>
        )}
      </div>
    </div>
  );
}

// ─── Legend ───────────────────────────────────────────────────
function ChartLegend() {
  return (
    <div className="flex items-center gap-4 flex-wrap">
      {[
        { label: 'Peak (≤5 min)',   color: '#dc2626' },
        { label: 'Normal (6–10)',   color: '#5E6C5B' },
        { label: 'Low (>10)',       color: '#686867' },
      ].map(({ label, color }) => (
        <div key={label} className="flex items-center gap-1.5">
          <span className="w-2.5 h-2.5 rounded-full" style={{ backgroundColor: color }} />
          <span className="text-2xs font-mono text-ink-muted">{label}</span>
        </div>
      ))}
    </div>
  );
}

// ─── Summary KPIs ─────────────────────────────────────────────
interface ChartSummaryProps {
  predictions: HourlyPrediction[];
}

function ChartSummary({ predictions }: ChartSummaryProps) {
  const total = predictions.reduce((s, p) => s + p.predicted_passengers, 0);
  const peakHours = predictions.filter(p => getDemandStatus(p.predicted_headway_minutes) === 'PEAK');
  const maxHour = predictions.reduce(
    (max, p) => p.predicted_passengers > max.predicted_passengers ? p : max,
    predictions[0]
  );

  const stats = [
    { label: 'Total Predicted',  value: total.toLocaleString(),         unit: 'pax' },
    { label: 'Peak Hours',       value: String(peakHours.length),       unit: 'hrs' },
    { label: 'Busiest Hour',     value: formatHourLabel(maxHour?.hour ?? 18), unit: `${maxHour?.predicted_passengers?.toLocaleString() ?? '—'} pax` },
    { label: 'Model Version',    value: predictions[0]?.model_version ?? 'v3', unit: '' },
  ];

  return (
    <div className="grid grid-cols-2 sm:grid-cols-4 gap-3 mt-4">
      {stats.map(({ label, value, unit }) => (
        <div
          key={label}
          className="bg-surface-base rounded-xl p-3 flex flex-col gap-0.5 border border-surface-border"
        >
          <p className="data-label">{label}</p>
          <p className="font-mono font-bold text-base text-ink-primary tabular-nums leading-tight">
            {value}
            {unit && <span className="text-xs font-normal text-ink-muted ml-1">{unit}</span>}
          </p>
        </div>
      ))}
    </div>
  );
}

// ─── Chart ────────────────────────────────────────────────────
function ChartSkeleton() {
  return (
    <div className="flex flex-col gap-4">
      <div className="skeleton h-52 w-full rounded-xl" />
      <div className="grid grid-cols-4 gap-3">
        {[1,2,3,4].map(i => <div key={i} className="skeleton h-14 rounded-xl" />)}
      </div>
    </div>
  );
}

export function DemandForecastChart() {
  const { data: predictions = [], isLoading, isError, isPlaceholderData } = useHourlyPredictions();

  const currentHour = new Date().getHours();

  // Build chart data — colour each bar by its demand status
  const chartData = predictions.map(p => ({
    ...p,
    status: getDemandStatus(p.predicted_headway_minutes),
    isCurrent: p.hour === currentHour,
  }));

  // Gradient stop positions for PEAK zones
  const peakThreshold = predictions.find(p => getDemandStatus(p.predicted_headway_minutes) === 'PEAK')
    ?.predicted_passengers ?? 9000;

  return (
    <div className="card p-5 flex flex-col gap-4">
      {/* Header */}
      <div className="flex items-start justify-between gap-4 flex-wrap">
        <div className="flex items-center gap-2.5">
          <div className="w-8 h-8 rounded-lg bg-brand/10 flex items-center justify-center">
            <Brain className="w-4 h-4 text-brand" />
          </div>
          <div>
            <h2 className="font-display font-bold text-base text-ink-primary">
              Blue Line Demand Forecast
            </h2>
            <p className="text-xs text-ink-muted">
              LSTM · {predictions[0]?.prediction_date ?? 'Today'} · Operational hours 06:00–23:00
            </p>
          </div>
        </div>
        <div className="flex items-center gap-1.5 text-xs text-ink-muted bg-surface-base px-2.5 py-1.5 rounded-lg border border-surface-border">
          <TrendingUp className="w-3.5 h-3.5 text-brand" />
          {predictions.reduce((s, p) => s + p.predicted_passengers, 0).toLocaleString()} pax predicted today
          {isPlaceholderData && (
            <span className="ml-1 text-2xs font-mono text-ink-muted bg-surface-border px-1.5 py-0.5 rounded">
              demo
            </span>
          )}
        </div>
      </div>

      {isLoading ? (
        <ChartSkeleton />
      ) : isError && predictions.length === 0 ? (
        <div className="flex items-center justify-center h-52 text-sm text-ink-muted">
          Forecast unavailable — sign in as operator or admin to generate predictions
        </div>
      ) : (
        <motion.div
          initial={{ opacity: 0 }}
          animate={{ opacity: 1 }}
          transition={{ duration: 0.5 }}
        >
          {/* Chart */}
          <ResponsiveContainer width="100%" height={220}>
            <AreaChart data={chartData} margin={{ top: 4, right: 4, left: -20, bottom: 0 }}>
              <defs>
                <linearGradient id="demandGradient" x1="0" y1="0" x2="0" y2="1">
                  <stop offset="0%"   stopColor="#5E6C5B" stopOpacity={0.25} />
                  <stop offset="100%" stopColor="#5E6C5B" stopOpacity={0.02} />
                </linearGradient>
              </defs>

              <CartesianGrid
                strokeDasharray="3 3"
                stroke="var(--surface-border)"
                vertical={false}
              />

              <XAxis
                dataKey="hour"
                tickFormatter={formatHourLabel}
                tick={{ fontSize: 10, fontFamily: 'JetBrains Mono', fill: 'var(--ink-muted)' }}
                axisLine={false}
                tickLine={false}
                interval={1}
              />

              <YAxis
                tickFormatter={formatPassengers}
                tick={{ fontSize: 10, fontFamily: 'JetBrains Mono', fill: 'var(--ink-muted)' }}
                axisLine={false}
                tickLine={false}
                width={44}
              />

              <Tooltip content={<CustomTooltip />} cursor={{ stroke: 'var(--brand)', strokeWidth: 1, strokeDasharray: '4 2' }} />

              {/* Peak threshold reference */}
              <ReferenceLine
                y={peakThreshold}
                stroke="#dc2626"
                strokeDasharray="4 3"
                strokeWidth={1}
                label={{
                  value: 'PEAK',
                  position: 'insideTopRight',
                  fontSize: 9,
                  fontFamily: 'JetBrains Mono',
                  fill: '#dc2626',
                }}
              />

              {/* Current hour reference */}
              {currentHour >= 6 && currentHour <= 23 && (
                <ReferenceLine
                  x={currentHour}
                  stroke="var(--brand)"
                  strokeWidth={2}
                  label={{
                    value: 'NOW',
                    position: 'insideTopLeft',
                    fontSize: 9,
                    fontFamily: 'JetBrains Mono',
                    fill: 'var(--brand)',
                  }}
                />
              )}

              <Area
                type="monotone"
                dataKey="predicted_passengers"
                stroke="#5E6C5B"
                strokeWidth={2}
                fill="url(#demandGradient)"
                dot={(props) => {
                  const { cx, cy, payload } = props as { cx: number; cy: number; payload: { status: DemandStatus; isCurrent: boolean } };
                  if (payload.status !== 'PEAK') return <g key={`dot-${cx}`} />;
                  return (
                    <circle
                      key={`dot-${cx}`}
                      cx={cx}
                      cy={cy}
                      r={payload.isCurrent ? 5 : 3}
                      fill="#dc2626"
                      stroke="var(--surface-raised)"
                      strokeWidth={2}
                    />
                  );
                }}
                activeDot={{ r: 5, fill: '#5E6C5B', stroke: 'var(--surface-raised)', strokeWidth: 2 }}
                animationDuration={1000}
                animationEasing="ease-out"
              />
            </AreaChart>
          </ResponsiveContainer>

          <ChartLegend />
          <ChartSummary predictions={predictions} />
        </motion.div>
      )}
    </div>
  );
}
