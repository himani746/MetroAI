import { Suspense } from 'react';
import { motion } from 'framer-motion';
import type { Variants } from 'framer-motion';
import { PageWrapper } from '@/components/layout/PageWrapper';
import { DashboardKPIs } from './DashboardKPIs';
import { AlertsPanel } from './AlertsPanel';
import { LiveTrainsPanel } from './LiveTrainsPanel';
import { DemandForecastChart } from './DemandForecastChart';
import { JourneyPlanner } from './JourneyPlanner';
import { useAlerts } from '@/hooks/useAlerts';

const containerVariants: Variants = {
  hidden: {},
  show: { transition: { staggerChildren: 0.07 } },
};

const rowVariants: Variants = {
  hidden: { opacity: 0, y: 16 },
  show:   { opacity: 1, y: 0 },
};

const rowTransition = { duration: 0.35, ease: 'easeOut' } as const;

export default function DashboardPage() {
  return (
    <PageWrapper>
      {/* Page title row */}
      <div className="flex items-center justify-between mb-5 flex-wrap gap-3">
        <div>
          <h1 className="font-display font-bold text-2xl text-ink-primary tracking-tight">
            Live Operations
          </h1>
          <p className="text-sm text-ink-muted mt-0.5">
            Blue Line · Aluva ↔ Tripunithura Terminal · 25 stations
          </p>
        </div>
        <div className="flex items-center gap-2 px-3 py-1.5 rounded-xl bg-surface-raised border border-surface-border">
          <span className="w-2 h-2 rounded-full bg-forest animate-pulse-slow" />
          <span className="text-xs font-mono font-semibold text-ink-secondary">
            LIVE DASHBOARD
          </span>
        </div>
      </div>

      <motion.div
        variants={containerVariants}
        initial="hidden"
        animate="show"
        className="flex flex-col gap-4"
      >
        {/* Row 1 — KPI metrics */}
        <motion.div variants={rowVariants} transition={rowTransition}>
          <DashboardKPIs />
        </motion.div>

        {/* Row 2 — Alerts (conditional) */}
        <motion.div variants={rowVariants} transition={rowTransition}>
          <AlertsRow />
        </motion.div>

        {/* Row 3 — Live Trains + Journey Planner */}
        <motion.div
          variants={rowVariants}
          transition={rowTransition}
          className="grid grid-cols-1 xl:grid-cols-[1fr_320px] gap-4 items-start"
        >
          <LiveTrainsPanel />
          <JourneyPlanner />
        </motion.div>

        {/* Row 4 — Demand Forecast */}
        <motion.div variants={rowVariants} transition={rowTransition}>
          <DemandForecastChart />
        </motion.div>
      </motion.div>
    </PageWrapper>
  );
}

function AlertsRow() {
  const { data: alerts = [], isLoading } = useAlerts();
  const hasActive = isLoading || alerts.some(a => !a.is_resolved);
  if (!hasActive) return null;
  return (
    <Suspense fallback={null}>
      <AlertsPanel />
    </Suspense>
  );
}
