import { Train, Users, Clock, Activity } from 'lucide-react';
import { MetricCard } from './MetricCard';
import { useLiveTrains } from '@/hooks/useLiveTrains';
import { useHourlyPredictions } from '@/hooks/useHourlyPredictions';
import { useTrainStore } from '@/store/useTrainStore';
import { getDemandStatus } from '@/types/prediction.types';

export function DashboardKPIs() {
  const { data: pollTrains = [], isLoading: trainsLoading } = useLiveTrains();
  const { data: predictions = [], isLoading: predsLoading } = useHourlyPredictions();

  // Prefer live WS trains when connected — same logic as LiveTrainsPanel
  const wsTrains        = useTrainStore(s => s.trains);
  const wsConnected     = useTrainStore(s => s.wsConnected);
  const approvedHeadway = useTrainStore(s => s.approvedHeadway);
  const approvedTrainCount = useTrainStore(s => s.approvedTrainCount);

  const trains = wsConnected && wsTrains.length > 0 ? wsTrains : pollTrains;
  const activeTrains = trains.filter(t => t.status !== 'out_of_service');
  // Use approved train count as the authoritative active count when set,
  // otherwise fall back to what the simulation is actually reporting
  const activeTrainCount = approvedTrainCount ?? activeTrains.length;

  const currentHour = new Date().getHours();
  const currentPred = predictions.find(p => p.hour === currentHour)
    ?? predictions.find(p => p.hour === 18);

  const avgOccupancy = activeTrains.length > 0
    ? Math.round(activeTrains.reduce((sum, t) => sum + t.occupancy, 0) / activeTrains.length)
    : 0;

  // Use admin-approved headway if set, otherwise fall back to model prediction
  const displayHeadway = approvedHeadway ?? currentPred?.predicted_headway_minutes ?? null;
  const demandStatus = displayHeadway ? getDemandStatus(displayHeadway) : 'NORMAL';

  const statusAccent = demandStatus === 'PEAK' ? 'peak'
    : demandStatus === 'NORMAL' ? 'success'
    : 'default';

  return (
    <div className="grid grid-cols-2 lg:grid-cols-4 gap-3">
      <MetricCard
        label="Active Trains"
        value={trainsLoading && !wsConnected ? '—' : activeTrainCount}
        unit={`/ ${approvedTrainCount ?? 6}`}
        subtext={approvedTrainCount
          ? `${approvedTrainCount} trains approved · ${approvedHeadway ?? '?'} min headway`
          : 'Blue Line in service'
        }
        trend="flat"
        trendLabel="nominal"
        icon={<Train className="w-4 h-4" />}
        loading={trainsLoading && !wsConnected}
      />

      <MetricCard
        label="Current Demand"
        value={trainsLoading && !wsConnected ? '—' : `${avgOccupancy}%`}
        subtext="Avg occupancy across trains"
        trend={avgOccupancy > 75 ? 'up' : avgOccupancy < 40 ? 'down' : 'flat'}
        trendLabel={avgOccupancy > 75 ? 'high load' : avgOccupancy < 40 ? 'low load' : 'stable'}
        icon={<Users className="w-4 h-4" />}
        accent={avgOccupancy > 80 ? 'peak' : avgOccupancy > 60 ? 'warning' : 'default'}
        loading={trainsLoading && !wsConnected}
      />

      <MetricCard
        label="Predicted Pax"
        value={predsLoading ? '—' : currentPred
          ? (currentPred.predicted_passengers / 1000).toFixed(1)
          : '—'
        }
        unit="k"
        subtext={`This hour · ${currentPred?.model_version ?? 'v3'}`}
        trend={demandStatus === 'PEAK' ? 'up' : demandStatus === 'LOW' ? 'down' : 'flat'}
        trendLabel={demandStatus}
        icon={<Activity className="w-4 h-4" />}
        accent={demandStatus === 'PEAK' ? 'peak' : demandStatus === 'NORMAL' ? 'success' : 'default'}
        loading={predsLoading}
      />

      <MetricCard
        label="Headway"
        value={predsLoading ? '—' : displayHeadway ?? '—'}
        unit="min"
        subtext={approvedHeadway ? 'Admin approved' : 'AI-optimised frequency'}
        trend={demandStatus === 'PEAK' ? 'down' : 'flat'}
        trendLabel={demandStatus === 'PEAK' ? 'peak freq' : 'standard'}
        icon={<Clock className="w-4 h-4" />}
        accent={statusAccent}
        loading={predsLoading}
      />
    </div>
  );
}
