import { motion } from 'framer-motion';
import { ArrowRight, ArrowLeft, Radio, Pause } from 'lucide-react';
import { cn } from '@/utils/cn';
import type { LiveTrain, TrainStatus } from '@/types/train.types';
import { getOccupancyLevel } from '@/types/train.types';

// ─── Occupancy Bar ────────────────────────────────────────────
interface OccupancyBarProps {
  occupancy: number;
}

function OccupancyBar({ occupancy }: OccupancyBarProps) {
  const level = getOccupancyLevel(occupancy);

  const barColor: Record<string, string> = {
    low:         'bg-forest',
    moderate:    'bg-warning',
    high:        'bg-orange-500',
    overcrowded: 'bg-danger',
  };

  const textColor: Record<string, string> = {
    low:         'text-forest dark:text-[#91ae8e]',
    moderate:    'text-warning',
    high:        'text-orange-500',
    overcrowded: 'text-danger',
  };

  const levelLabel: Record<string, string> = {
    low: 'Low', moderate: 'Moderate', high: 'High', overcrowded: 'Full',
  };

  return (
    <div className="flex flex-col gap-1">
      <div className="flex justify-between items-center">
        <span className={cn('text-2xs font-mono font-semibold uppercase tracking-wider', textColor[level])}>
          {levelLabel[level]}
        </span>
        <span className="text-2xs font-mono text-ink-muted tabular-nums">{occupancy}%</span>
      </div>
      <div className="h-1.5 w-full bg-surface-border rounded-full overflow-hidden">
        <motion.div
          className={cn('h-full rounded-full', barColor[level])}
          initial={{ width: 0 }}
          animate={{ width: `${occupancy}%` }}
          transition={{ duration: 0.8, ease: [0.16, 1, 0.3, 1] }}
        />
      </div>
    </div>
  );
}

// ─── Status Badge ─────────────────────────────────────────────
const statusConfig: Record<TrainStatus, {
  icon: React.ReactNode;
  label: string;
  className: string;
}> = {
  at_station:      { icon: <Pause className="w-3 h-3" />,  label: 'At Station',  className: 'text-brand bg-brand/10' },
  moving:          { icon: <Radio className="w-3 h-3" />,  label: 'En Route',    className: 'text-forest dark:text-[#91ae8e] bg-forest/10' },
  out_of_service:  { icon: <Pause className="w-3 h-3" />,  label: 'Out of Svc', className: 'text-ink-muted bg-surface-base' },
};

// ─── Train Card ───────────────────────────────────────────────
interface TrainCardProps {
  train: LiveTrain;
  index?: number;
}

export function TrainCard({ train, index = 0 }: TrainCardProps) {
  const { icon, label, className: statusClass } = statusConfig[train.status];
  const isNorthbound = train.direction === 'aluva';

  return (
    <motion.div
      layout
      initial={{ opacity: 0, y: 10 }}
      animate={{ opacity: 1, y: 0 }}
      transition={{ duration: 0.3, delay: index * 0.06, ease: [0.16, 1, 0.3, 1] }}
      className="card p-4 flex flex-col gap-3 hover:shadow-card-md transition-shadow"
    >
      {/* Top row: train ID + status */}
      <div className="flex items-center justify-between">
        <div className="flex items-center gap-2">
          {/* Train icon — direction indicator */}
          <div className={cn(
            'w-8 h-8 rounded-lg flex items-center justify-center text-white text-xs font-mono font-bold',
            isNorthbound ? 'bg-midnight dark:bg-sky/20' : 'bg-brand'
          )}>
            {isNorthbound
              ? <ArrowLeft className="w-4 h-4" />
              : <ArrowRight className="w-4 h-4" />
            }
          </div>
          <div>
            <p className="font-mono font-bold text-sm text-ink-primary leading-none">{train.train_id}</p>
            <p className="text-2xs text-ink-muted mt-0.5 leading-none">
              {isNorthbound ? '→ Aluva' : '→ Tripunithura'}
            </p>
          </div>
        </div>

        {/* Status badge */}
        <span className={cn(
          'flex items-center gap-1 px-2 py-1 rounded-lg text-2xs font-mono font-semibold uppercase tracking-wide',
          statusClass
        )}>
          {icon}
          {label}
        </span>
      </div>

      {/* Station */}
      <div className="flex items-baseline gap-1.5">
        <span className="data-label">Station</span>
        <span className="text-sm font-semibold text-ink-primary truncate">
          {train.station ?? '—'}
        </span>
      </div>

      {/* Occupancy */}
      <OccupancyBar occupancy={train.occupancy} />
    </motion.div>
  );
}

// ─── Skeleton ─────────────────────────────────────────────────
export function TrainCardSkeleton() {
  return (
    <div className="card p-4 flex flex-col gap-3">
      <div className="flex items-center justify-between">
        <div className="flex items-center gap-2">
          <div className="skeleton w-8 h-8 rounded-lg" />
          <div className="flex flex-col gap-1">
            <div className="skeleton h-3.5 w-16 rounded" />
            <div className="skeleton h-2.5 w-24 rounded" />
          </div>
        </div>
        <div className="skeleton h-6 w-20 rounded-lg" />
      </div>
      <div className="skeleton h-3 w-32 rounded" />
      <div className="flex flex-col gap-1">
        <div className="flex justify-between">
          <div className="skeleton h-2.5 w-12 rounded" />
          <div className="skeleton h-2.5 w-8 rounded" />
        </div>
        <div className="skeleton h-1.5 w-full rounded-full" />
      </div>
    </div>
  );
}

// ─── Train List ───────────────────────────────────────────────
interface TrainListProps {
  trains: LiveTrain[];
  isLoading: boolean;
  isError: boolean;
}

function TrainsEmpty() {
  return (
    <div className="flex flex-col items-center gap-3 py-10 col-span-full text-center">
      <div className="w-10 h-10 rounded-full bg-surface-border flex items-center justify-center">
        <Radio className="w-5 h-5 text-ink-muted" />
      </div>
      <div>
        <p className="text-sm font-medium text-ink-primary">No active trains</p>
        <p className="text-xs text-ink-muted mt-0.5">Service data will appear here</p>
      </div>
    </div>
  );
}

export function TrainList({ trains, isLoading, isError }: TrainListProps) {
  const activeTrains = trains.filter(t => t.status !== 'out_of_service');

  if (isError) {
    return (
      <div className="flex items-center justify-center py-10 text-sm text-danger">
        Failed to load train data
      </div>
    );
  }

  return (
    <div className="grid grid-cols-1 sm:grid-cols-2 xl:grid-cols-3 gap-3">
      {isLoading
        ? Array.from({ length: 6 }).map((_, i) => <TrainCardSkeleton key={i} />)
        : activeTrains.length === 0
          ? <TrainsEmpty />
          : activeTrains.map((train, i) => (
              <TrainCard key={train.train_id} train={train} index={i} />
            ))
      }
    </div>
  );
}
