import type { ReactNode } from 'react';

export function FormField({
  id,
  label,
  error,
  children,
}: {
  id: string;
  label: string;
  error?: string;
  children: ReactNode;
}) {
  return (
    <div className="flex flex-col gap-1.5">
      <label
        htmlFor={id}
        className="font-label text-label-md text-light-on-surface-variant dark:text-dark-on-surface-variant"
      >
        {label}
      </label>
      {children}
      {error ? (
        <span className="font-label text-label-sm text-light-error dark:text-dark-error">
          {error}
        </span>
      ) : null}
    </div>
  );
}
