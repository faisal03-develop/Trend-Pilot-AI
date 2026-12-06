import { forwardRef, type ButtonHTMLAttributes, type ReactNode } from 'react';
import { cn } from '@/lib/utils';

export type ButtonVariant =
  | 'primary'
  | 'secondary'
  | 'tertiary'
  | 'destructive'
  | 'accent'
  | 'icon';

export interface ButtonProps extends ButtonHTMLAttributes<HTMLButtonElement> {
  variant?: ButtonVariant;
  size?: 'sm' | 'md';
  children: ReactNode;
}

const VARIANT_STYLES: Record<ButtonVariant, string> = {
  primary:
    'bg-light-primary text-light-on-primary dark:bg-dark-primary dark:text-dark-on-primary hover:bg-light-primary-container dark:hover:bg-dark-primary-container focus-visible:ring-light-secondary dark:focus-visible:ring-dark-secondary',
  accent:
    'bg-light-secondary text-light-on-secondary dark:bg-dark-secondary dark:text-dark-on-secondary hover:opacity-95 focus-visible:ring-light-secondary dark:focus-visible:ring-dark-secondary',
  secondary:
    'bg-light-surface-container-lowest text-light-on-surface border border-light-outline-variant dark:bg-dark-surface-container-lowest dark:text-dark-on-surface dark:border-dark-outline-variant hover:bg-light-surface-container-low dark:hover:bg-dark-surface-container-low focus-visible:ring-light-secondary dark:focus-visible:ring-dark-secondary',
  tertiary:
    'text-light-on-surface-variant dark:text-dark-on-surface-variant hover:bg-light-surface-container-low hover:text-light-on-surface dark:hover:bg-dark-surface-container-low dark:hover:text-dark-on-surface focus-visible:ring-light-secondary dark:focus-visible:ring-dark-secondary',
  destructive:
    'bg-light-error-container text-light-on-error-container dark:bg-dark-error-container dark:text-dark-on-error-container hover:opacity-90 focus-visible:ring-light-error dark:focus-visible:ring-dark-error',
  icon:
    'w-9 h-9 p-0 border border-light-outline-variant bg-light-surface-container-lowest text-light-on-surface-variant dark:border-dark-outline-variant dark:bg-dark-surface-container-lowest dark:text-dark-on-surface-variant hover:bg-light-surface-container-low hover:text-light-on-surface dark:hover:bg-dark-surface-container-low dark:hover:text-dark-on-surface focus-visible:ring-light-secondary dark:focus-visible:ring-dark-secondary',
};

export const Button = forwardRef<HTMLButtonElement, ButtonProps>(
  ({ variant = 'primary', size = 'md', className, type = 'button', children, ...props }, ref) => {
    const sizeStyle =
      variant === 'icon'
        ? ''
        : size === 'sm'
          ? 'px-2.5 py-1 rounded-xs font-label text-label-md'
          : 'px-4 py-2 rounded-sm font-label text-label-lg';

    return (
      <button
        ref={ref}
        type={type}
        className={cn(
          'inline-flex items-center justify-center gap-gutter-sm rounded-sm transition-colors duration-state-change ease-state-change focus-visible:outline-none focus-visible:ring-2 disabled:opacity-45 disabled:pointer-events-none whitespace-nowrap',
          VARIANT_STYLES[variant],
          sizeStyle,
          className,
        )}
        {...props}
      >
        {children}
      </button>
    );
  },
);

Button.displayName = 'Button';
