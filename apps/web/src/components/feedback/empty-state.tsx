import type { ReactNode } from 'react';
import { Inbox } from 'lucide-react';

export function EmptyState({
  title,
  description,
  action,
}: {
  title: string;
  description: string;
  action?: ReactNode;
}) {
  return (
    <div className="rounded border border-light-outline-variant bg-light-surface-container-lowest dark:border-dark-outline-variant dark:bg-dark-surface-container-lowest p-8 flex flex-col items-center text-center gap-3">
      <span className="w-10 h-10 rounded-sm bg-light-surface-container-low dark:bg-dark-surface-container-low flex items-center justify-center text-light-outline dark:text-dark-outline">
        <Inbox className="w-5 h-5" aria-hidden="true" />
      </span>
      <div className="flex flex-col gap-1 max-w-md">
        <h3 className="font-headline text-headline-sm text-light-on-surface dark:text-dark-on-surface">
          {title}
        </h3>
        <p className="font-body text-body-sm text-light-on-surface-variant dark:text-dark-on-surface-variant">
          {description}
        </p>
      </div>
      {action}
    </div>
  );
}
