import { RefreshCw, Wifi, WifiOff } from 'lucide-react';
import { motion } from 'framer-motion';
import { cn } from '@/utils/cn';
import { useLiveTrains } from '@/hooks/useLiveTrains';
import { useTrainStore } from '@/store/useTrainStore';
import { TrainList } from './TrainCard';
import { currentTimeString } from '@/utils/formatters';

export function LiveTrainsPanel() {
  const { data: trains = [], isLoading, isError, isFetching, refetch } = useLiveTrains();
  const { wsConnected, lastUpdated } = useTrainStore();

  // Prefer WS trains if connected, otherwise use polled data
  const wsTrains = useTrainStore(s => s.trains);
  const displayTrains = wsConnected && wsTrains.length > 0 ? wsTrains : trains;

  const activeCount = displayTrains.filter(t => t.status !== 'out_of_service').length;

  return (
    <div className="card p-5 flex flex-col gap-4">
      {/* Header */}
      <div className="flex items-center justify-between flex-wrap gap-2">
        <div className="flex items-center gap-3">
          <h2 className="font-display font-bold text-base text-ink-primary">Live Trains</h2>

          {/* Active count badge */}
          <motion.span
            key={activeCount}
            initial={{ scale: 0.8 }}
            animate={{ scale: 1 }}
            className="text-2xs font-mono font-bold px-2 py-0.5 rounded-full bg-brand/10 text-brand"
          >
            {activeCount} active
          </motion.span>
        </div>

        <div className="flex items-center gap-2">
          {/* Connection status */}
          <div className="flex items-center gap-1.5 text-2xs font-mono text-ink-muted">
            {wsConnected ? (
              <>
                <Wifi className="w-3 h-3 text-forest dark:text-[#91ae8e]" />
                <span className="text-forest dark:text-[#91ae8e]">Live</span>
              </>
            ) : (
              <>
                <WifiOff className="w-3 h-3" />
                <span>Polling</span>
              </>
            )}
          </div>

          {/* Last updated */}
          {lastUpdated && (
            <span className="text-2xs font-mono text-ink-muted hidden sm:block">
              {currentTimeString()}
            </span>
          )}

          {/* Refresh button */}
          {!wsConnected && (
            <button
              onClick={() => void refetch()}
              disabled={isFetching}
              className="p-1.5 rounded-lg text-ink-muted hover:text-ink-primary hover:bg-surface-base transition-colors disabled:opacity-50"
              aria-label="Refresh train data"
            >
              <RefreshCw className={cn('w-3.5 h-3.5', isFetching && 'animate-spin')} />
            </button>
          )}
        </div>
      </div>

      {/* Direction legend */}
      <div className="flex gap-4">
        {[
          { color: 'bg-brand', label: '→ Tripunithura', dir: 'Southbound' },
          { color: 'bg-midnight dark:bg-sky/30', label: '→ Aluva', dir: 'Northbound' },
        ].map(({ color, label, dir }) => (
          <div key={dir} className="flex items-center gap-1.5">
            <span className={cn('w-3 h-3 rounded-sm', color)} />
            <span className="text-2xs font-mono text-ink-muted">{label}</span>
          </div>
        ))}
      </div>

      {/* Train grid */}
      <TrainList
        trains={displayTrains}
        isLoading={isLoading}
        isError={isError}
      />
    </div>
  );
}
