import { type ReactNode, type HTMLAttributes } from 'react';
import { cn } from '@/utils/cn';

interface CardProps extends HTMLAttributes<HTMLDivElement> {
  children: ReactNode;
  /** Extra padding beyond the default */
  padded?: boolean;
  hover?: boolean;
}

export function Card({ children, padded = true, hover = false, className, ...props }: CardProps) {
  return (
    <div
      className={cn(
        'card shadow-card',
        padded && 'p-5',
        hover && 'transition-shadow duration-200 hover:shadow-card-md cursor-pointer',
        className
      )}
      {...props}
    >
      {children}
    </div>
  );
}

export function CardHeader({
  children,
  className,
  ...props
}: HTMLAttributes<HTMLDivElement>) {
  return (
    <div className={cn('flex items-center justify-between mb-4', className)} {...props}>
      {children}
    </div>
  );
}

export function CardTitle({
  children,
  className,
  ...props
}: HTMLAttributes<HTMLHeadingElement>) {
  return (
    <h2
      className={cn('font-display font-bold text-base text-ink-primary tracking-tight', className)}
      {...props}
    >
      {children}
    </h2>
  );
}
