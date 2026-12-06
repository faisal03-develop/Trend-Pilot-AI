import { forwardRef, type InputHTMLAttributes, type SelectHTMLAttributes, type TextareaHTMLAttributes } from 'react';
import { cn } from '@/lib/utils';

export const Input = forwardRef<HTMLInputElement, InputHTMLAttributes<HTMLInputElement>>(
  ({ className, ...props }, ref) => (
    <input
      ref={ref}
      className={cn(
        'h-9 w-full rounded-sm border border-light-outline-variant bg-light-surface text-light-on-surface placeholder:text-light-outline dark:border-dark-outline-variant dark:bg-dark-surface dark:text-dark-on-surface dark:placeholder:text-dark-outline font-body text-body-sm px-3 focus:outline-none focus:ring-2 focus:ring-light-secondary dark:focus:ring-dark-secondary',
        className,
      )}
      {...props}
    />
  ),
);
Input.displayName = 'Input';

export const Select = forwardRef<HTMLSelectElement, SelectHTMLAttributes<HTMLSelectElement>>(
  ({ className, children, ...props }, ref) => (
    <select
      ref={ref}
      className={cn(
        'h-9 rounded-sm border border-light-outline-variant bg-light-surface-container-lowest dark:border-dark-outline-variant dark:bg-dark-surface-container-lowest font-label text-label-lg text-light-on-surface dark:text-dark-on-surface px-3 focus:outline-none focus:ring-2 focus:ring-light-secondary dark:focus:ring-dark-secondary',
        className,
      )}
      {...props}
    >
      {children}
    </select>
  ),
);
Select.displayName = 'Select';

export const Textarea = forwardRef<
  HTMLTextAreaElement,
  TextareaHTMLAttributes<HTMLTextAreaElement>
>(({ className, ...props }, ref) => (
  <textarea
    ref={ref}
    className={cn(
      'w-full rounded-sm border border-light-outline-variant bg-light-surface text-light-on-surface dark:border-dark-outline-variant dark:bg-dark-surface dark:text-dark-on-surface font-body text-body-md p-4 focus:outline-none focus:ring-2 focus:ring-light-secondary dark:focus:ring-dark-secondary',
      className,
    )}
    {...props}
  />
));
Textarea.displayName = 'Textarea';
