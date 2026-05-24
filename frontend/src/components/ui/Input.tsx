import { type InputHTMLAttributes, forwardRef } from 'react';
import { cn } from '@/utils/cn';

interface InputProps extends InputHTMLAttributes<HTMLInputElement> {
  label?: string;
  error?: string;
}

export const Input = forwardRef<HTMLInputElement, InputProps>(
  ({ label, error, className, id, ...props }, ref) => (
    <div className="flex flex-col gap-1.5">
      {label && (
        <label htmlFor={id} className="text-2xs font-semibold uppercase tracking-widest text-ink-muted">
          {label}
        </label>
      )}
      <input
        ref={ref}
        id={id}
        className={cn(
          'w-full bg-surface-base border border-surface-border',
          'text-ink-primary text-sm px-3 py-2.5 rounded-xl',
          'placeholder:text-ink-muted',
          'focus:outline-none focus:ring-2 focus:ring-brand focus:border-brand',
          'transition-colors duration-150',
          error && 'border-danger focus:ring-danger',
          className,
        )}
        {...props}
      />
      {error && <p className="text-2xs text-danger">{error}</p>}
    </div>
  )
);
Input.displayName = 'Input';
