import { type SelectHTMLAttributes, forwardRef } from 'react';
import { ChevronDown } from 'lucide-react';
import { cn } from '@/utils/cn';

interface SelectProps extends SelectHTMLAttributes<HTMLSelectElement> {
  label?: string;
  error?: string;
}

export const Select = forwardRef<HTMLSelectElement, SelectProps>(
  ({ label, error, className, id, children, ...props }, ref) => (
    <div className="flex flex-col gap-1.5">
      {label && (
        <label htmlFor={id} className="text-2xs font-semibold uppercase tracking-widest text-ink-muted">
          {label}
        </label>
      )}
      <div className="relative">
        <select
          ref={ref}
          id={id}
          className={cn(
            'w-full appearance-none bg-surface-base border border-surface-border',
            'text-ink-primary text-sm px-3 py-2.5 pr-9 rounded-xl',
            'focus:outline-none focus:ring-2 focus:ring-brand focus:border-brand',
            'transition-colors duration-150 cursor-pointer',
            error && 'border-danger focus:ring-danger',
            className,
          )}
          {...props}
        >
          {children}
        </select>
        <ChevronDown className="absolute right-3 top-1/2 -translate-y-1/2 w-4 h-4 text-ink-muted pointer-events-none" />
      </div>
      {error && <p className="text-2xs text-danger">{error}</p>}
    </div>
  )
);
Select.displayName = 'Select';
