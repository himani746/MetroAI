import { type ReactNode } from 'react';
import { cn } from '@/utils/cn';

type BadgeVariant = 'default' | 'success' | 'warning' | 'danger' | 'info' | 'outline';

interface BadgeProps {
  variant?: BadgeVariant;
  children: ReactNode;
  className?: string;
  dot?: boolean;
}

const variantStyles: Record<BadgeVariant, string> = {
  default: 'bg-surface-border text-ink-secondary',
  success: 'bg-forest/15 text-forest dark:text-[#91ae8e]',
  warning: 'bg-warning/15 text-warning',
  danger:  'bg-danger/15 text-danger',
  info:    'bg-sky/30 text-midnight dark:text-sky',
  outline: 'border border-surface-border text-ink-muted',
};

const dotStyles: Record<BadgeVariant, string> = {
  default: 'bg-ink-muted',
  success: 'bg-forest',
  warning: 'bg-warning',
  danger:  'bg-danger',
  info:    'bg-brand',
  outline: 'bg-ink-muted',
};

export function Badge({ variant = 'default', children, className, dot }: BadgeProps) {
  return (
    <span
      className={cn(
        'inline-flex items-center gap-1.5 px-2 py-0.5 rounded-full',
        'text-2xs font-semibold font-mono uppercase tracking-wider',
        variantStyles[variant],
        className
      )}
    >
      {dot && (
        <span className={cn('w-1.5 h-1.5 rounded-full shrink-0', dotStyles[variant])} />
      )}
      {children}
    </span>
  );
}
