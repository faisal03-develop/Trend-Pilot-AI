'use client';

import { Button } from '@/components/ui/button';

export default function GlobalError({
  error,
  reset,
}: {
  error: Error & { digest?: string };
  reset: () => void;
}) {
  return (
    <div className="min-h-screen flex items-center justify-center bg-light-surface dark:bg-dark-surface p-6">
      <div className="max-w-md w-full rounded border border-light-outline-variant bg-light-surface-container-lowest dark:border-dark-outline-variant dark:bg-dark-surface-container-lowest p-6 flex flex-col gap-4">
        <span className="font-mono text-mono-sm text-light-error dark:text-dark-error">
          Runtime Error
        </span>
        <h1 className="font-headline text-headline-md text-light-on-surface dark:text-dark-on-surface">
          Something went wrong
        </h1>
        <p className="font-body text-body-sm text-light-on-surface-variant dark:text-dark-on-surface-variant">
          {error.message || 'An unexpected error occurred while rendering this view.'}
        </p>
        <div>
          <Button onClick={reset}>Retry</Button>
        </div>
      </div>
    </div>
  );
}
