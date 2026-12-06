import type { ReactNode } from 'react';
import { cn } from '@/lib/utils';

export type BadgeVariant =
  | 'numeric'
  | 'success'
  | 'info'
  | 'warning'
  | 'error'
  | 'neutral';

export interface BadgeProps {
  variant?: BadgeVariant;
  children: ReactNode;
  className?: string;
}

const VARIANT_CLASSES: Record<BadgeVariant, string> = {
  numeric:
    'min-w-[20px] h-5 px-1.5 bg-light-secondary-container text-light-on-secondary-container dark:bg-dark-secondary-container dark:text-dark-on-secondary-container tabular-nums',
  success: 'px-2 py-0.5 bg-success-container text-on-success-container',
  info: 'px-2 py-0.5 bg-info-container text-on-info-container',
  warning: 'px-2 py-0.5 bg-warning-container text-on-warning-container',
  error:
    'px-2 py-0.5 bg-light-error-container text-light-on-error-container dark:bg-dark-error-container dark:text-dark-on-error-container',
  neutral:
    'px-2 py-0.5 bg-light-surface-container text-light-on-surface dark:bg-dark-surface-container dark:text-dark-on-surface',
};

export function Badge({ variant = 'neutral', children, className }: BadgeProps) {
  return (
    <span
      role="status"
      className={cn(
        'inline-flex items-center justify-center rounded-xs font-label text-label-sm whitespace-nowrap shrink-0',
        VARIANT_CLASSES[variant],
        className,
      )}
    >
      {children}
    </span>
  );
}

export function BadgeDot({
  label = 'New activity',
  className,
}: {
  label?: string;
  className?: string;
}) {
  return (
    <span
      role="status"
      aria-label={label}
      className={cn(
        'inline-block w-2 h-2 rounded-full bg-light-secondary dark:bg-dark-secondary',
        className,
      )}
    />
  );
}
