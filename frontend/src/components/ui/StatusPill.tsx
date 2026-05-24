import { cn } from '@/utils/cn';
import type { OccupancyLevel } from '@/types/train.types';

interface OccupancyPillProps {
  level: OccupancyLevel;
  pct: number;
  className?: string;
}

const levelConfig: Record<OccupancyLevel, { label: string; bar: string; text: string }> = {
  low:         { label: 'Low',         bar: 'bg-forest',   text: 'text-forest dark:text-[#91ae8e]' },
  moderate:    { label: 'Moderate',    bar: 'bg-warning',  text: 'text-warning' },
  high:        { label: 'High',        bar: 'bg-orange-500', text: 'text-orange-500' },
  overcrowded: { label: 'Overcrowded', bar: 'bg-danger',   text: 'text-danger' },
};

export function OccupancyPill({ level, pct, className }: OccupancyPillProps) {
  const { label, bar, text } = levelConfig[level];
  return (
    <div className={cn('flex flex-col gap-1', className)}>
      <div className="flex items-center justify-between">
        <span className={cn('text-2xs font-mono font-semibold uppercase tracking-wider', text)}>
          {label}
        </span>
        <span className="text-2xs font-mono text-ink-muted">{pct}%</span>
      </div>
      <div className="h-1 w-full bg-surface-border rounded-full overflow-hidden">
        <div
          className={cn('h-full rounded-full transition-all duration-700', bar)}
          style={{ width: `${pct}%` }}
        />
      </div>
    </div>
  );
}

interface TrainStatusProps {
  isDelayed?: boolean;
}
export function TrainStatusBadge({ isDelayed }: TrainStatusProps) {
  return (
    <span
      className={cn(
        'text-2xs font-mono font-semibold uppercase tracking-wider px-2 py-0.5 rounded-full',
        isDelayed
          ? 'bg-danger/10 text-danger'
          : 'bg-forest/15 text-forest dark:text-[#91ae8e]'
      )}
    >
      {isDelayed ? '● Delayed' : '● On Time'}
    </span>
  );
}
