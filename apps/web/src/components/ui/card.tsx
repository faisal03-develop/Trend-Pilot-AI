import type { HTMLAttributes, ReactNode } from 'react';
import { cn } from '@/lib/utils';

export interface CardProps extends HTMLAttributes<HTMLElement> {
  interactive?: boolean;
  active?: boolean;
  children: ReactNode;
}

export function Card({
  interactive = false,
  active = false,
  className,
  children,
  ...props
}: CardProps) {
  return (
    <article
      className={cn(
        'rounded border bg-light-surface-container-lowest dark:bg-dark-surface-container-lowest p-5',
        active
          ? 'border-light-secondary dark:border-dark-secondary'
          : 'border-light-outline-variant dark:border-dark-outline-variant',
        interactive &&
          'cursor-pointer hover:border-light-secondary dark:hover:border-dark-secondary transition-colors duration-state-change ease-state-change',
        className,
      )}
      {...props}
    >
      {children}
    </article>
  );
}
