import type { ReactNode } from 'react';

export function PageHeader({
  title,
  description,
  actions,
}: {
  title: string;
  description: string;
  actions?: ReactNode;
}) {
  return (
    <section className="flex flex-col sm:flex-row sm:items-center justify-between gap-4">
      <div className="flex flex-col gap-1">
        <h1 className="font-headline text-headline-lg text-light-on-surface dark:text-dark-on-surface">
          {title}
        </h1>
        <p className="font-body text-body-md text-light-on-surface-variant dark:text-dark-on-surface-variant">
          {description}
        </p>
      </div>
      {actions ? <div className="flex flex-wrap items-center gap-gutter-sm">{actions}</div> : null}
    </section>
  );
}
