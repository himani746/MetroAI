import { type ReactNode } from 'react';
import { cn } from '@/utils/cn';
import { X, AlertCircle, AlertTriangle, Info } from 'lucide-react';
import type { AlertSeverity } from '@/store/useAlertStore';

interface AlertProps {
  severity: AlertSeverity;
  message: string;
  onDismiss?: () => void;
  className?: string;
}

const config: Record<AlertSeverity, { icon: ReactNode; classes: string }> = {
  info: {
    icon: <Info className="w-4 h-4 shrink-0" />,
    classes: 'bg-sky/20 border-sky text-midnight dark:text-sky dark:bg-sky/10',
  },
  warning: {
    icon: <AlertTriangle className="w-4 h-4 shrink-0" />,
    classes: 'bg-warning/10 border-warning/40 text-warning',
  },
  critical: {
    icon: <AlertCircle className="w-4 h-4 shrink-0" />,
    classes: 'bg-danger/10 border-danger/40 text-danger',
  },
};

export function Alert({ severity, message, onDismiss, className }: AlertProps) {
  const { icon, classes } = config[severity];
  return (
    <div
      className={cn(
        'flex items-center gap-3 px-4 py-3 rounded-xl border text-sm font-medium',
        classes,
        className
      )}
    >
      {icon}
      <span className="flex-1">{message}</span>
      {onDismiss && (
        <button
          onClick={onDismiss}
          className="opacity-60 hover:opacity-100 transition-opacity"
          aria-label="Dismiss alert"
        >
          <X className="w-4 h-4" />
        </button>
      )}
    </div>
  );
}
