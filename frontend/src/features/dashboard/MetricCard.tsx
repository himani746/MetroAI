import { type ReactNode } from 'react';
import { motion } from 'framer-motion';
import { TrendingUp, TrendingDown, Minus } from 'lucide-react';
import { cn } from '@/utils/cn';

type TrendDirection = 'up' | 'down' | 'flat';

interface MetricCardProps {
  label: string;
  value: string | number;
  unit?: string;
  subtext?: string;
  trend?: TrendDirection;
  trendLabel?: string;
  icon?: ReactNode;
  /** Visual accent variant */
  accent?: 'default' | 'peak' | 'warning' | 'success';
  loading?: boolean;
}

const accentStyles: Record<string, string> = {
  default: 'border-surface-border',
  peak:    'border-danger/40 bg-danger/5',
  warning: 'border-warning/40 bg-warning/5',
  success: 'border-brand/40 bg-brand/5',
};

const trendConfig: Record<TrendDirection, { icon: ReactNode; color: string; label: string }> = {
  up:   { icon: <TrendingUp className="w-3 h-3" />,   color: 'text-forest dark:text-[#91ae8e]', label: 'up' },
  down: { icon: <TrendingDown className="w-3 h-3" />, color: 'text-danger',                     label: 'down' },
  flat: { icon: <Minus className="w-3 h-3" />,        color: 'text-ink-muted',                  label: 'flat' },
};

export function MetricCard({
  label,
  value,
  unit,
  subtext,
  trend,
  trendLabel,
  icon,
  accent = 'default',
  loading = false,
}: MetricCardProps) {
  if (loading) return <MetricCardSkeleton />;

  return (
    <motion.div
      className={cn('card p-5 flex flex-col gap-3 border', accentStyles[accent])}
      initial={{ opacity: 0, y: 8 }}
      animate={{ opacity: 1, y: 0 }}
      transition={{ duration: 0.3, ease: [0.16, 1, 0.3, 1] }}
    >
      {/* Header */}
      <div className="flex items-start justify-between">
        <p className="data-label">{label}</p>
        {icon && (
          <span className="w-8 h-8 rounded-lg bg-surface-base flex items-center justify-center text-ink-muted">
            {icon}
          </span>
        )}
      </div>

      {/* Value */}
      <div className="flex items-end gap-1.5">
        <span className="font-display font-bold text-3xl text-ink-primary tabular-nums leading-none">
          {value}
        </span>
        {unit && (
          <span className="text-sm font-medium text-ink-muted mb-0.5">{unit}</span>
        )}
      </div>

      {/* Footer */}
      <div className="flex items-center justify-between mt-auto">
        {subtext && (
          <p className="text-xs text-ink-muted">{subtext}</p>
        )}
        {trend && (
          <div className={cn('flex items-center gap-1 text-xs font-medium', trendConfig[trend].color)}>
            {trendConfig[trend].icon}
            {trendLabel}
          </div>
        )}
      </div>
    </motion.div>
  );
}

function MetricCardSkeleton() {
  return (
    <div className="card p-5 flex flex-col gap-3">
      <div className="skeleton h-3 w-20 rounded" />
      <div className="skeleton h-8 w-28 rounded" />
      <div className="skeleton h-3 w-16 rounded" />
    </div>
  );
}
