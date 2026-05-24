import { useState, useEffect } from 'react';
import { useMutation } from '@tanstack/react-query';
import { motion, AnimatePresence } from 'framer-motion';
import {
  Brain, CheckCircle2, XCircle, Clock, AlertCircle,
  RefreshCw, Users, TrendingUp, ShieldCheck, Timer,
} from 'lucide-react';
import { PageWrapper, PageHeader } from '@/components/layout/PageWrapper';
import { Button } from '@/components/ui/Button';
import { adminService } from '@/services/admin.service';
import { apiClient } from '@/services/api';
import { useHourlyPredictions } from '@/hooks/useHourlyPredictions';
import { queryClient } from '@/services/queryClient';
import { useTrainStore } from '@/store/useTrainStore';
import { queryKeys } from '@/services/queryKeys';
import { getDemandStatus } from '@/types/prediction.types';
import { cn } from '@/utils/cn';

const rowVariants = {
  hidden: { opacity: 0, y: 16 },
  show:   { opacity: 1, y: 0, transition: { duration: 0.35, ease: [0.16, 1, 0.3, 1] as const } },
};
const containerVariants = {
  hidden: {},
  show: { transition: { staggerChildren: 0.07 } },
};

interface OptimizeResponse {
  predicted_passengers: number;
  trains_required: number;
  headway_minutes: number;
  status: string;
  train_capacity_used: number;
}

// ─── Countdown hook — seconds until next clock hour ──────────
function useCountdownToNextHour() {
  const [secondsLeft, setSecondsLeft] = useState(() => {
    const now = new Date();
    return 3600 - (now.getMinutes() * 60 + now.getSeconds());
  });

  useEffect(() => {
    const id = setInterval(() => {
      const now = new Date();
      setSecondsLeft(3600 - (now.getMinutes() * 60 + now.getSeconds()));
    }, 1000);
    return () => clearInterval(id);
  }, []);

  const mins = Math.floor(secondsLeft / 60);
  const secs = secondsLeft % 60;
  return { secondsLeft, label: `${String(mins).padStart(2, '0')}:${String(secs).padStart(2, '0')}` };
}

// ─── Approved State — shows active headway + countdown ───────
function ApprovedState({
  headway,
  approvedBy,
  approvedAt,
  approvedHour,
  onReject,
  isRejecting,
  isReOptimizing,
}: {
  headway: number;
  approvedBy: string;
  approvedAt: string;
  approvedHour: number;
  onReject: () => void;
  isRejecting: boolean;
  isReOptimizing: boolean;
}) {
  const { label: countdown, secondsLeft } = useCountdownToNextHour();
  const nextHour = (approvedHour + 1) % 24;
  const status = getDemandStatus(headway);
  const statusColor = status === 'PEAK' ? 'text-danger' : status === 'NORMAL' ? 'text-brand' : 'text-ink-muted';
  const statusBg    = status === 'PEAK' ? 'bg-danger/10' : status === 'NORMAL' ? 'bg-brand/10' : 'bg-surface-base';
  const urgency     = secondsLeft < 300; // last 5 minutes of the hour

  return (
    <div className="card p-5 flex flex-col gap-5">
      {/* Header */}
      <div className="flex items-center gap-2.5">
        <div className="w-8 h-8 rounded-lg bg-brand/10 flex items-center justify-center">
          <CheckCircle2 className="w-4 h-4 text-brand" />
        </div>
        <div>
          <h2 className="font-display font-bold text-base text-ink-primary">
            Headway Active
          </h2>
          <p className="text-xs text-ink-muted">
            Approved by {approvedBy} at {new Date(approvedAt).toLocaleTimeString([], { hour: '2-digit', minute: '2-digit' })}
            · Valid for {approvedHour}:00–{nextHour}:00
          </p>
        </div>
      </div>

      {/* Active headway display */}
      <div className={cn(
        'rounded-2xl border-2 p-5 flex flex-col gap-4',
        status === 'PEAK' ? 'border-danger/40 bg-danger/5' : 'border-brand/40 bg-brand/5'
      )}>
        <div className="flex items-end justify-between">
          <div>
            <p className="data-label mb-1">Active Headway</p>
            <div className="flex items-end gap-2">
              <span className="font-display font-bold text-5xl text-ink-primary tabular-nums leading-none">
                {headway}
              </span>
              <span className="text-lg font-medium text-ink-muted mb-1">min</span>
            </div>
          </div>
          <span className={cn(
            'text-xs font-mono font-bold uppercase tracking-wider px-3 py-1.5 rounded-xl',
            statusColor, statusBg
          )}>
            {status}
          </span>
        </div>

        {/* Countdown to next approval */}
        <div className={cn(
          'flex items-center justify-between rounded-xl px-4 py-3 border',
          urgency
            ? 'bg-warning/10 border-warning/30'
            : 'bg-surface-raised border-surface-border'
        )}>
          <div className="flex items-center gap-2">
            <Timer className={cn('w-4 h-4', urgency ? 'text-warning' : 'text-ink-muted')} />
            <span className={cn('text-xs font-medium', urgency ? 'text-warning' : 'text-ink-muted')}>
              {urgency ? 'Next approval due soon' : `Next approval at ${nextHour}:00`}
            </span>
          </div>
          <span className={cn(
            'font-mono font-bold text-base tabular-nums',
            urgency ? 'text-warning' : 'text-ink-primary'
          )}>
            {countdown}
          </span>
        </div>
      </div>

      {/* Reject option */}
      <div className="flex flex-col gap-2">
        <p className="text-xs text-ink-muted text-center">
          Reject only if there is a sudden surge in passengers
        </p>
        <Button
          fullWidth
          variant="danger"
          loading={isRejecting || isReOptimizing}
          icon={<XCircle className="w-3.5 h-3.5" />}
          onClick={onReject}
        >
          Reject &amp; Re-compute
        </Button>
      </div>
    </div>
  );
}

// ─── Pending State — shows recommendation + Approve/Reject ───
function PendingState({
  recommendedHeadway,
  recommendedPassengers,
  recommendedTrains,
  rejectCount,
  modelVersion,
  currentHour,
  approvedHour,
  onApprove,
  onReject,
  isApproving,
  isRejecting,
  isReOptimizing,
  approveError,
  rejectedMsg,
}: {
  recommendedHeadway: number;
  recommendedPassengers: number;
  recommendedTrains: number | null;
  rejectCount: number;
  modelVersion: string;
  currentHour: number;
  approvedHour: number | null;
  onApprove: (h: number) => void;
  onReject: () => void;
  isApproving: boolean;
  isRejecting: boolean;
  isReOptimizing: boolean;
  approveError: Error | null;
  rejectedMsg: string;
}) {
  const status = getDemandStatus(recommendedHeadway);
  const statusColor = status === 'PEAK' ? 'text-danger' : status === 'NORMAL' ? 'text-brand' : 'text-ink-muted';
  const statusBg    = status === 'PEAK' ? 'bg-danger/10' : status === 'NORMAL' ? 'bg-brand/10' : 'bg-surface-base';
  const isPending   = isApproving || isRejecting || isReOptimizing;

  // Label: "12:00 forecast" or "Re-optimised ×2"
  const slotLabel = approvedHour !== null
    ? `Re-optimised ×${rejectCount} for ${currentHour}:00`
    : `${currentHour}:00 forecast`;

  return (
    <div className="card p-5 flex flex-col gap-5">
      {/* Header */}
      <div className="flex items-center gap-2.5">
        <div className="w-8 h-8 rounded-lg bg-brand/10 flex items-center justify-center">
          <Brain className="w-4 h-4 text-brand" />
        </div>
        <div>
          <h2 className="font-display font-bold text-base text-ink-primary">
            AI Headway Recommendation
          </h2>
          <p className="text-xs text-ink-muted">
            Model {modelVersion} · {slotLabel}
            {isReOptimizing && <span className="ml-2 text-brand">· Computing…</span>}
          </p>
        </div>
        {isReOptimizing && <RefreshCw className="w-4 h-4 text-brand animate-spin ml-auto" />}
      </div>

      {/* Recommendation */}
      <div className={cn(
        'rounded-2xl border-2 p-5 flex flex-col gap-4 transition-colors',
        status === 'PEAK' ? 'border-danger/40 bg-danger/5' : 'border-brand/30 bg-brand/5'
      )}>
        <div className="flex items-end justify-between">
          <div>
            <p className="data-label mb-1">Recommended Headway</p>
            <div className="flex items-end gap-2">
              <span className="font-display font-bold text-5xl text-ink-primary tabular-nums leading-none">
                {recommendedHeadway}
              </span>
              <span className="text-lg font-medium text-ink-muted mb-1">min</span>
            </div>
          </div>
          <span className={cn(
            'text-xs font-mono font-bold uppercase tracking-wider px-3 py-1.5 rounded-xl',
            statusColor, statusBg
          )}>
            {status}
          </span>
        </div>

        <div className="grid grid-cols-3 gap-3">
          {[
            { icon: <Users className="w-3.5 h-3.5" />,    label: 'Predicted Pax',  value: recommendedPassengers.toLocaleString() },
            { icon: <TrendingUp className="w-3.5 h-3.5" />, label: 'Trains Needed', value: recommendedTrains != null ? String(recommendedTrains) : String(Math.ceil(recommendedPassengers / 1000)) },
            { icon: <Clock className="w-3.5 h-3.5" />,    label: 'Valid Until',    value: `${(currentHour + 1) % 24}:00` },
          ].map(({ icon, label, value }) => (
            <div key={label} className="bg-surface-raised rounded-xl p-3 border border-surface-border flex flex-col gap-1">
              <div className="flex items-center gap-1.5 text-ink-muted">
                {icon}
                <span className="data-label">{label}</span>
              </div>
              <span className="font-mono font-bold text-sm text-ink-primary tabular-nums">{value}</span>
            </div>
          ))}
        </div>
      </div>

      {/* Messages */}
      <AnimatePresence mode="wait">
        {rejectedMsg && (
          <motion.div
            key="rejected"
            initial={{ opacity: 0, y: -4 }} animate={{ opacity: 1, y: 0 }} exit={{ opacity: 0 }}
            className="flex items-center gap-2 text-xs text-warning bg-warning/10 px-3 py-2 rounded-lg"
          >
            <RefreshCw className="w-3.5 h-3.5 shrink-0" />
            {rejectedMsg}
          </motion.div>
        )}
        {approveError && (
          <motion.div
            key="error"
            initial={{ opacity: 0, y: -4 }} animate={{ opacity: 1, y: 0 }} exit={{ opacity: 0 }}
            className="flex items-center gap-2 text-xs text-danger bg-danger/10 px-3 py-2 rounded-lg"
          >
            <AlertCircle className="w-3.5 h-3.5 shrink-0" />
            {approveError.message}
          </motion.div>
        )}
      </AnimatePresence>

      {/* Actions */}
      <div className="flex gap-3">
        <Button
          fullWidth
          loading={isApproving}
          disabled={isPending}
          icon={<CheckCircle2 className="w-3.5 h-3.5" />}
          onClick={() => onApprove(recommendedHeadway)}
        >
          Approve {recommendedHeadway} min
        </Button>
        <Button
          fullWidth
          variant="danger"
          loading={isRejecting || isReOptimizing}
          disabled={isPending}
          icon={<XCircle className="w-3.5 h-3.5" />}
          onClick={onReject}
        >
          Reject
        </Button>
      </div>
    </div>
  );
}

// ─── Main Decision Panel ──────────────────────────────────────
function HeadwayDecisionPanel() {
  const { data: predictions = [] } = useHourlyPredictions();
  const { setApprovedHeadway, setApprovedTrainCount, setCurrentApproval, currentApproval } = useTrainStore();

  const currentHour = new Date().getHours();
  const approvalIsActive = currentApproval !== null && currentApproval.hour === currentHour;

  const currentPred = predictions.find(p => p.hour === currentHour)
    ?? predictions.find(p => p.hour === 18)
    ?? predictions[0];

  const [aiHeadway, setAiHeadway]       = useState<number | null>(null);
  const [aiPassengers, setAiPassengers] = useState<number | null>(null);
  const [aiTrains, setAiTrains]         = useState<number | null>(null);
  const [rejectCount, setRejectCount]   = useState(0);
  const [rejectedMsg, setRejectedMsg]   = useState('');

  const recommendedHeadway    = aiHeadway    ?? currentPred?.predicted_headway_minutes ?? 10;
  const recommendedPassengers = aiPassengers ?? currentPred?.predicted_passengers      ?? 0;
  const recommendedTrains     = aiTrains;

  // Re-optimize — defined before any useEffect that calls it
  const { mutate: reOptimize, isPending: isReOptimizing } = useMutation({
    mutationFn: async (passengers: number): Promise<OptimizeResponse> => {
      const { data } = await apiClient.post<OptimizeResponse>('/ml/optimize-headway', {
        predicted_passengers: passengers,
      });
      return data;
    },
    onSuccess: (data) => {
      setAiHeadway(data.headway_minutes);
      setAiPassengers(data.predicted_passengers);
      setAiTrains(data.trains_required);
      setRejectedMsg('');
    },
  });

  // Clear overrides when clock hour changes
  useEffect(() => {
    setAiHeadway(null);
    setAiPassengers(null);
    setAiTrains(null);
    setRejectCount(0);
    setRejectedMsg('');
  }, [currentHour]);

  // Auto-fetch trains_required when prediction loads and no approval is active
  useEffect(() => {
    if (!currentPred || approvalIsActive) return;
    reOptimize(currentPred.predicted_passengers);
  // eslint-disable-next-line react-hooks/exhaustive-deps
  }, [currentPred?.hour, approvalIsActive]);

  const { mutate: approve, isPending: isApproving, error: approveError, reset: resetApprove } = useMutation({
    mutationFn: ({ headway, trains }: { headway: number; trains: number }) =>
      adminService.approveHeadway(headway, trains),
    onSuccess: (data) => {
      setApprovedHeadway(data.headway_minutes);
      setApprovedTrainCount(data.trains_required);
      setCurrentApproval({
        hour: currentHour,
        headway: data.headway_minutes,
        trainsRequired: data.trains_required,
        approvedAt: data.applied_at,
        approvedBy: data.applied_by,
      });
      void queryClient.invalidateQueries({ queryKey: queryKeys.predictions.hourly() });
      setAiHeadway(null);
      setAiPassengers(null);
      setAiTrains(null);
      setRejectCount(0);
      setRejectedMsg('');
    },
  });

  // Reject
  const { mutate: reject, isPending: isRejecting } = useMutation({
    mutationFn: () => apiClient.post('/admin/reject-headway'),
    onSuccess: () => {
      resetApprove();
      setCurrentApproval(null);
      setApprovedHeadway(null);
      setApprovedTrainCount(null);
      const newCount = rejectCount + 1;
      setRejectCount(newCount);
      setRejectedMsg(`Rejected. Re-computing optimal headway for ${currentHour}:00…`);
      reOptimize(recommendedPassengers || currentPred?.predicted_passengers || 5000);
    },
  });

  if (!currentPred) {
    return (
      <div className="card p-6 flex flex-col items-center justify-center gap-3 min-h-[200px] text-center">
        <Brain className="w-8 h-8 text-ink-muted" />
        <p className="text-sm text-ink-muted">No forecast data available for today.</p>
      </div>
    );
  }

  // APPROVED state — show active headway + countdown
  if (approvalIsActive) {
    return (
      <ApprovedState
        headway={currentApproval!.headway}
        approvedBy={currentApproval!.approvedBy}
        approvedAt={currentApproval!.approvedAt}
        approvedHour={currentApproval!.hour}
        onReject={() => reject()}
        isRejecting={isRejecting}
        isReOptimizing={isReOptimizing}
      />
    );
  }

  // PENDING state — show recommendation for this hour
  return (
    <PendingState
      recommendedHeadway={recommendedHeadway}
      recommendedPassengers={recommendedPassengers}
      recommendedTrains={recommendedTrains}
      rejectCount={rejectCount}
      modelVersion={currentPred.model_version}
      currentHour={currentHour}
      approvedHour={currentApproval?.hour ?? null}
      onApprove={(h) => { resetApprove(); approve({ headway: h, trains: recommendedTrains ?? 6 }); }}
      onReject={() => reject()}
      isApproving={isApproving}
      isRejecting={isRejecting}
      isReOptimizing={isReOptimizing}
      approveError={approveError as Error | null}
      rejectedMsg={rejectedMsg}
    />
  );
}

// ─── Forecast Summary ─────────────────────────────────────────
function ForecastSummaryPanel() {
  const { data: predictions = [] } = useHourlyPredictions();
  const currentApproval = useTrainStore(s => s.currentApproval);
  const currentHour = new Date().getHours();

  const peakHours  = predictions.filter(p => getDemandStatus(p.predicted_headway_minutes) === 'PEAK');
  const totalPax   = predictions.reduce((s, p) => s + p.predicted_passengers, 0);
  const minHeadway = predictions.length ? Math.min(...predictions.map(p => p.predicted_headway_minutes)) : 0;

  return (
    <div className="card p-5 flex flex-col gap-4">
      <div className="flex items-center gap-2.5">
        <div className="w-8 h-8 rounded-lg bg-brand/10 flex items-center justify-center">
          <ShieldCheck className="w-4 h-4 text-brand" />
        </div>
        <div>
          <h2 className="font-display font-bold text-base text-ink-primary">Today's Forecast</h2>
          <p className="text-xs text-ink-muted">
            {predictions[0]?.prediction_date ?? 'Demo data'} · {predictions.length} hours
          </p>
        </div>
      </div>

      <div className="grid grid-cols-2 gap-3">
        {[
          { label: 'Total Predicted Pax', value: (totalPax / 1000).toFixed(1), unit: 'k' },
          { label: 'Peak Hours',          value: String(peakHours.length),      unit: 'hrs' },
          { label: 'Min Headway Today',   value: String(minHeadway),            unit: 'min' },
          { label: 'Model Version',       value: predictions[0]?.model_version ?? 'v3', unit: '' },
        ].map(({ label, value, unit }) => (
          <div key={label} className="bg-surface-base rounded-xl p-3 border border-surface-border">
            <p className="data-label mb-1">{label}</p>
            <p className="font-mono font-bold text-sm text-ink-primary tabular-nums">
              {value}
              {unit && <span className="text-xs font-normal text-ink-muted ml-1">{unit}</span>}
            </p>
          </div>
        ))}
      </div>

      {/* Hourly approval status */}
      <div>
        <p className="data-label mb-2">Hourly Approval Status</p>
        <div className="flex flex-wrap gap-1.5">
          {predictions.map(p => {
            const isApproved = currentApproval?.hour === p.hour;
            const isCurrent  = p.hour === currentHour;
            return (
              <span
                key={p.hour}
                className={cn(
                  'text-2xs font-mono font-bold px-2 py-1 rounded-lg border transition-colors',
                  isApproved
                    ? 'bg-brand/15 text-brand border-brand/30'
                    : isCurrent
                      ? 'bg-warning/10 text-warning border-warning/30'
                      : 'bg-surface-base text-ink-muted border-surface-border'
                )}
              >
                {p.hour}:00
                {isApproved && ' ✓'}
                {isCurrent && !isApproved && ' ●'}
              </span>
            );
          })}
        </div>
      </div>
    </div>
  );
}

// ─── Page ─────────────────────────────────────────────────────
export default function AdminPage() {
  return (
    <PageWrapper>
      <PageHeader
        title="Admin Panel"
        subtitle="AI-driven headway management · Blue Line operations"
      />

      <motion.div
        variants={containerVariants}
        initial="hidden"
        animate="show"
        className="grid grid-cols-1 lg:grid-cols-2 gap-5"
      >
        <motion.div variants={rowVariants} className="lg:col-span-2 lg:grid lg:grid-cols-2 lg:gap-5">
          <HeadwayDecisionPanel />
          <ForecastSummaryPanel />
        </motion.div>

        <motion.div variants={rowVariants} className="lg:col-span-2">
          <div className="card p-5 border border-brand/20 bg-brand/5">
            <div className="flex items-start gap-3">
              <Brain className="w-4 h-4 text-brand mt-0.5 shrink-0" />
              <div>
                <p className="text-sm font-semibold text-ink-primary mb-1">Approval Policy</p>
                <p className="text-xs text-ink-muted leading-relaxed">
                  Each approval covers exactly one clock hour (e.g. 12:00–13:00). The system
                  presents a new AI recommendation at the start of each hour. Once approved,
                  the headway is locked until the hour ends — only an emergency rejection
                  triggers an immediate re-computation. Approvals are broadcast to all
                  connected clients via WebSocket.
                </p>
              </div>
            </div>
          </div>
        </motion.div>
      </motion.div>
    </PageWrapper>
  );
}
