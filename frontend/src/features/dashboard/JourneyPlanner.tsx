import { useState } from 'react';
import { useMutation } from '@tanstack/react-query';
import { motion, AnimatePresence } from 'framer-motion';
import { ArrowLeftRight, Navigation2, Clock, CreditCard, MapPin, ChevronDown } from 'lucide-react';
import { cn } from '@/utils/cn';
import { journeyService } from '@/services/journey.service';
import { Button } from '@/components/ui/Button';
import { BLUE_LINE_STATIONS } from '@/utils/constants';
import type { JourneyResult } from '@/types/journey.types';

// ─── Station Select ───────────────────────────────────────────
interface StationSelectProps {
  id: string;
  label: string;
  value: string;
  onChange: (v: string) => void;
  excludeStation?: string;
}

function StationSelect({ id, label, value, onChange, excludeStation }: StationSelectProps) {
  const options = BLUE_LINE_STATIONS.filter(s => s !== excludeStation);
  return (
    <div className="flex flex-col gap-1.5">
      <label htmlFor={id} className="data-label">{label}</label>
      <div className="relative">
        <select
          id={id}
          value={value}
          onChange={e => onChange(e.target.value)}
          className={cn(
            'w-full appearance-none pl-9 pr-8 py-2.5 rounded-xl text-sm font-medium',
            'bg-surface-base border border-surface-border',
            'text-ink-primary',
            'focus:outline-none focus:border-brand transition-colors',
            'cursor-pointer'
          )}
        >
          <option value="">Select station…</option>
          {options.map(s => <option key={s} value={s}>{s}</option>)}
        </select>
        <MapPin className="absolute left-2.5 top-1/2 -translate-y-1/2 w-4 h-4 text-ink-muted pointer-events-none" />
        <ChevronDown className="absolute right-2.5 top-1/2 -translate-y-1/2 w-4 h-4 text-ink-muted pointer-events-none" />
      </div>
    </div>
  );
}

// ─── Journey Result Card ──────────────────────────────────────
function JourneyResultCard({ result }: { result: JourneyResult }) {
  const [showStops, setShowStops] = useState(false);

  return (
    <motion.div
      initial={{ opacity: 0, y: 8 }}
      animate={{ opacity: 1, y: 0 }}
      transition={{ duration: 0.3, ease: [0.16, 1, 0.3, 1] }}
      className="bg-surface-base rounded-xl border border-surface-border p-4 flex flex-col gap-4"
    >
      {/* Route header */}
      <div className="flex items-center gap-2 text-sm font-semibold text-ink-primary">
        <span className="truncate">{result.from_station}</span>
        <ArrowLeftRight className="w-3.5 h-3.5 shrink-0 text-brand" />
        <span className="truncate">{result.to_station}</span>
      </div>

      {/* KPIs */}
      <div className="grid grid-cols-3 gap-2">
        {[
          {
            icon: <Clock className="w-3.5 h-3.5" />,
            label: 'Duration',
            value: `${result.duration_minutes} min`,
          },
          {
            icon: <CreditCard className="w-3.5 h-3.5" />,
            label: 'Fare',
            value: `₹${result.fare_inr}`,
          },
          {
            icon: <Navigation2 className="w-3.5 h-3.5" />,
            label: 'Stops',
            value: String(result.stops),
          },
        ].map(({ icon, label, value }) => (
          <div
            key={label}
            className="flex flex-col items-center gap-1 bg-surface-raised rounded-lg p-2.5 border border-surface-border"
          >
            <span className="text-brand">{icon}</span>
            <span className="data-label">{label}</span>
            <span className="font-mono font-bold text-sm text-ink-primary tabular-nums">{value}</span>
          </div>
        ))}
      </div>

      {/* Direction badge */}
      <div className="flex items-center justify-between">
        <span className="text-2xs font-mono text-ink-muted uppercase tracking-wider">
          Direction
        </span>
        <span className="text-2xs font-mono font-bold text-brand uppercase">
          {result.direction === 'tripunithura' ? '→ Tripunithura' : '→ Aluva'}
        </span>
      </div>

      {/* Intermediate stations toggle */}
      {result.intermediate_stations.length > 0 && (
        <div>
          <button
            onClick={() => setShowStops(v => !v)}
            className="flex items-center gap-1.5 text-xs text-ink-muted hover:text-ink-primary transition-colors"
          >
            <ChevronDown className={cn('w-3.5 h-3.5 transition-transform', showStops && 'rotate-180')} />
            {showStops ? 'Hide' : 'Show'} {result.intermediate_stations.length} intermediate stops
          </button>

          <AnimatePresence>
            {showStops && (
              <motion.div
                initial={{ height: 0, opacity: 0 }}
                animate={{ height: 'auto', opacity: 1 }}
                exit={{ height: 0, opacity: 0 }}
                transition={{ duration: 0.25 }}
                className="overflow-hidden"
              >
                <div className="mt-2 flex flex-col">
                  {[result.from_station, ...result.intermediate_stations, result.to_station].map((station, i, arr) => (
                    <div key={station} className="flex items-start gap-2.5">
                      <div className="flex flex-col items-center">
                        <div className={cn(
                          'w-2 h-2 rounded-full border-2 mt-1 shrink-0',
                          i === 0 || i === arr.length - 1
                            ? 'border-brand bg-brand'
                            : 'border-surface-border bg-surface-base'
                        )} />
                        {i < arr.length - 1 && (
                          <div className="w-px h-4 bg-surface-border" />
                        )}
                      </div>
                      <span className={cn(
                        'text-xs pb-2 leading-none mt-0.5',
                        i === 0 || i === arr.length - 1
                          ? 'font-semibold text-ink-primary'
                          : 'text-ink-muted'
                      )}>
                        {station}
                      </span>
                    </div>
                  ))}
                </div>
              </motion.div>
            )}
          </AnimatePresence>
        </div>
      )}
    </motion.div>
  );
}

// ─── Main Component ───────────────────────────────────────────
export function JourneyPlanner() {
  const [from, setFrom] = useState('');
  const [to, setTo] = useState('');

  const { mutate, data: result, isPending, error, reset } = useMutation({
    mutationFn: journeyService.plan,
  });

  function handleSwap() {
    setFrom(to);
    setTo(from);
    reset();
  }

  function handleSubmit(e: React.FormEvent) {
    e.preventDefault();
    if (!from || !to) return;
    mutate({ from_station: from, to_station: to });
  }

  return (
    <div className="card p-5 flex flex-col gap-4 h-full">
      <div className="flex items-center justify-between">
        <h2 className="font-display font-bold text-base text-ink-primary">Journey Planner</h2>
        <span className="text-2xs font-mono text-ink-muted bg-surface-base px-2 py-1 rounded-lg border border-surface-border">
          Blue Line
        </span>
      </div>

      <form onSubmit={handleSubmit} className="flex flex-col gap-3">
        <StationSelect
          id="from-station"
          label="From"
          value={from}
          onChange={(v) => { setFrom(v); reset(); }}
          excludeStation={to}
        />

        {/* Swap button */}
        <div className="flex justify-center">
          <button
            type="button"
            onClick={handleSwap}
            disabled={!from && !to}
            className={cn(
              'p-1.5 rounded-lg border border-surface-border text-ink-muted',
              'hover:text-brand hover:border-brand transition-colors',
              'disabled:opacity-40 disabled:cursor-not-allowed'
            )}
            aria-label="Swap stations"
          >
            <ArrowLeftRight className="w-4 h-4" />
          </button>
        </div>

        <StationSelect
          id="to-station"
          label="To"
          value={to}
          onChange={(v) => { setTo(v); reset(); }}
          excludeStation={from}
        />

        <Button
          type="submit"
          fullWidth
          loading={isPending}
          disabled={!from || !to || from === to}
          icon={<Navigation2 className="w-3.5 h-3.5" />}
        >
          Plan Route
        </Button>
      </form>

      {/* Error */}
      {error && (
        <p className="text-xs text-danger bg-danger/10 rounded-lg px-3 py-2">
          {(error as Error).message}
        </p>
      )}

      {/* Result */}
      <AnimatePresence mode="wait">
        {result && <JourneyResultCard key={`${result.from_station}-${result.to_station}`} result={result} />}
      </AnimatePresence>
    </div>
  );
}
