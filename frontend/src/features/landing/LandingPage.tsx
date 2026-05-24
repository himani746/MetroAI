import { motion } from 'framer-motion';
import { Brain, Train, MapPin, BarChart3, Shield, Zap, ArrowRight } from 'lucide-react';
import { Link } from 'react-router-dom';
import { PageWrapper } from '@/components/layout/PageWrapper';
import { Button } from '@/components/ui/Button';
import { BLUE_LINE_STATIONS } from '@/utils/constants';

const features = [
  {
    icon: <Brain className="w-5 h-5" />,
    title: 'LSTM Demand Forecasting',
    desc: 'Deep learning model predicts hourly passenger demand across all 25 stations with event-aware adjustments.',
  },
  {
    icon: <Train className="w-5 h-5" />,
    title: 'Live Train Tracking',
    desc: 'Real-time train positions, occupancy levels, and headway data streamed via WebSocket.',
  },
  {
    icon: <MapPin className="w-5 h-5" />,
    title: 'Journey Planner',
    desc: 'Instant route calculation with fare, duration, and intermediate stops for any Blue Line journey.',
  },
  {
    icon: <BarChart3 className="w-5 h-5" />,
    title: 'Analytics Dashboard',
    desc: 'Operational KPIs, demand charts, and AI-optimised headway recommendations in one view.',
  },
  {
    icon: <Shield className="w-5 h-5" />,
    title: 'Admin Control Panel',
    desc: 'Approve or reject AI headway suggestions, trigger forecasts, and monitor system health.',
  },
  {
    icon: <Zap className="w-5 h-5" />,
    title: 'Smart Alerts',
    desc: 'Automated peak-load, delay, and disruption alerts with severity classification.',
  },
];

const containerVariants = {
  hidden: {},
  show: { transition: { staggerChildren: 0.08 } },
};

const itemVariants = {
  hidden: { opacity: 0, y: 20 },
  show:   { opacity: 1, y: 0, transition: { duration: 0.4, ease: [0.16, 1, 0.3, 1] as const } },
};

export default function LandingPage() {
  return (
    <PageWrapper>
      {/* Hero */}
      <motion.div
        className="flex flex-col items-center text-center py-16 gap-6"
        initial={{ opacity: 0, y: 24 }}
        animate={{ opacity: 1, y: 0 }}
        transition={{ duration: 0.5, ease: [0.16, 1, 0.3, 1] }}
      >
        <div className="flex items-center gap-2 px-3 py-1.5 rounded-full bg-brand/10 border border-brand/20">
          <span className="w-1.5 h-1.5 rounded-full bg-brand animate-pulse-slow" />
          <span className="text-2xs font-mono font-semibold text-brand uppercase tracking-widest">
            AI-Powered Metro Intelligence
          </span>
        </div>

        <h1 className="font-display font-bold text-4xl sm:text-5xl text-ink-primary tracking-tight max-w-2xl text-balance">
          Kochi Metro <span className="text-brand-gradient">Blue Line</span> Operations
        </h1>

        <p className="text-base text-ink-muted max-w-xl text-balance leading-relaxed">
          Real-time passenger demand forecasting, live train tracking, and AI-optimised headway
          management for the Aluva–Tripunithura corridor.
        </p>

        <div className="flex items-center gap-3 flex-wrap justify-center">
          <Link to="/dashboard">
            <Button size="lg" icon={<ArrowRight className="w-4 h-4" />}>
              Open Dashboard
            </Button>
          </Link>
          <Link to="/analytics">
            <Button size="lg" variant="secondary">
              View Analytics
            </Button>
          </Link>
        </div>

        {/* Stats row */}
        <div className="grid grid-cols-3 gap-6 mt-4 pt-6 border-t border-surface-border w-full max-w-sm">
          {[
            { value: '25', label: 'Stations' },
            { value: 'LSTM', label: 'ML Model' },
            { value: '500ms', label: 'WS Update' },
          ].map(({ value, label }) => (
            <div key={label} className="flex flex-col items-center gap-1">
              <span className="font-display font-bold text-2xl text-ink-primary">{value}</span>
              <span className="text-2xs font-mono text-ink-muted uppercase tracking-widest">{label}</span>
            </div>
          ))}
        </div>
      </motion.div>

      {/* Features grid */}
      <motion.div
        variants={containerVariants}
        initial="hidden"
        animate="show"
        className="grid grid-cols-1 sm:grid-cols-2 lg:grid-cols-3 gap-4 mt-4"
      >
        {features.map(({ icon, title, desc }) => (
          <motion.div
            key={title}
            variants={itemVariants}
            className="card p-5 flex flex-col gap-3 hover:shadow-card-md transition-shadow"
          >
            <div className="w-9 h-9 rounded-xl bg-brand/10 flex items-center justify-center text-brand">
              {icon}
            </div>
            <div>
              <h3 className="font-display font-semibold text-sm text-ink-primary mb-1">{title}</h3>
              <p className="text-xs text-ink-muted leading-relaxed">{desc}</p>
            </div>
          </motion.div>
        ))}
      </motion.div>

      {/* Station list */}
      <motion.div
        className="card p-5 mt-4"
        initial={{ opacity: 0 }}
        animate={{ opacity: 1 }}
        transition={{ delay: 0.4, duration: 0.4 }}
      >
        <div className="flex items-center justify-between mb-4">
          <h2 className="font-display font-bold text-base text-ink-primary">Blue Line Stations</h2>
          <span className="text-2xs font-mono text-ink-muted bg-surface-base px-2 py-1 rounded-lg border border-surface-border">
            Aluva ↔ Tripunithura · {BLUE_LINE_STATIONS.length} stations
          </span>
        </div>
        <div className="flex flex-wrap gap-2">
          {BLUE_LINE_STATIONS.map((name, i) => (
            <span
              key={name}
              className="flex items-center gap-1.5 text-xs font-medium px-2.5 py-1 rounded-lg bg-surface-base border border-surface-border text-ink-secondary"
            >
              <span className="text-2xs font-mono text-ink-muted tabular-nums">{String(i).padStart(2, '0')}</span>
              {name}
            </span>
          ))}
        </div>
      </motion.div>
    </PageWrapper>
  );
}
