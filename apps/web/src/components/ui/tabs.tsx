'use client';

import type { ReactNode } from 'react';
import { cn } from '@/lib/utils';

export interface TabOption<T extends string> {
  id: T;
  label: string;
  icon?: ReactNode;
}

interface TabsProps<T extends string> {
  ariaLabel: string;
  options: TabOption<T>[];
  value: T;
  onChange: (next: T) => void;
  className?: string;
}

export function Tabs<T extends string>({
  ariaLabel,
  options,
  value,
  onChange,
  className,
}: TabsProps<T>) {
  return (
    <div
      role="tablist"
      aria-label={ariaLabel}
      className={cn(
        'inline-flex items-center p-1 rounded-sm bg-light-surface-container-low border border-light-outline-variant dark:bg-dark-surface-container-low dark:border-dark-outline-variant gap-1',
        className,
      )}
    >
      {options.map((option) => {
        const active = option.id === value;
        return (
          <button
            key={option.id}
            role="tab"
            type="button"
            aria-selected={active}
            tabIndex={active ? 0 : -1}
            onClick={() => onChange(option.id)}
            className={cn(
              'inline-flex items-center gap-1.5 px-3 py-1.5 rounded-xs font-label text-label-lg transition-colors duration-state-change',
              active
                ? 'bg-light-surface-container-lowest text-light-on-surface shadow-sm dark:bg-dark-surface-container-lowest dark:text-dark-on-surface'
                : 'text-light-on-surface-variant dark:text-dark-on-surface-variant hover:text-light-on-surface dark:hover:text-dark-on-surface',
            )}
          >
            {option.icon}
            <span>{option.label}</span>
          </button>
        );
      })}
    </div>
  );
}
