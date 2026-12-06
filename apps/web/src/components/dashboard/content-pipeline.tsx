'use client';

import { CalendarCheck, CheckCircle2, Clock, FileEdit } from 'lucide-react';
import { PIPELINE_STAGES } from '@/services/mock-data';
import { useContentStore } from '@/stores/content.store';
import { cn } from '@/lib/utils';

const STAGE_ICONS = {
  'file-edit': FileEdit,
  clock: Clock,
  'calendar-check': CalendarCheck,
  'check-circle-2': CheckCircle2,
};

export function ContentPipeline() {
  const drafts = useContentStore((s) => s.drafts);
  const awaitingCount = drafts.filter((d) => d.status === 'awaiting_approval').length;
  const scheduledCount = drafts.filter((d) => d.status === 'scheduled').length + 3;

  const stages = PIPELINE_STAGES.map((stage) => {
    if (stage.id === 'awaiting-approval') return { ...stage, count: awaitingCount };
    if (stage.id === 'scheduled') return { ...stage, count: scheduledCount };
    return stage;
  });

  const totalItems = stages.reduce((acc, s) => acc + s.count, 0);

  return (
    <section
      aria-label="Content pipeline"
      className="rounded border border-light-outline-variant bg-light-surface-container-lowest dark:border-dark-outline-variant dark:bg-dark-surface-container-lowest p-5"
    >
      <div className="flex items-center justify-between gap-4 mb-4">
        <h2 className="font-headline text-headline-md text-light-on-surface dark:text-dark-on-surface">
          Content Pipeline
        </h2>
        <span className="font-body text-body-sm text-light-outline dark:text-dark-outline">
          {totalItems} total items across workflow
        </span>
      </div>

      <div className="grid grid-cols-1 sm:grid-cols-2 lg:grid-cols-4 gap-gutter-md">
        {stages.map((stage) => {
          const Icon = STAGE_ICONS[stage.icon];
          return (
            <div
              key={stage.id}
              className="p-4 rounded-sm border border-light-outline-variant bg-light-surface-container-low dark:border-dark-outline-variant dark:bg-dark-surface-container-low flex flex-col gap-2"
            >
              <div className="flex items-center justify-between">
                <span className="font-label text-label-lg text-light-on-surface-variant dark:text-dark-on-surface-variant">
                  {stage.label}
                </span>
                <Icon className={cn('w-4 h-4', stage.iconColorClass)} aria-hidden="true" />
              </div>
              <p className="font-headline text-headline-lg text-light-on-surface dark:text-dark-on-surface tabular-nums">
                {stage.count}
              </p>
              <div className="w-full h-1.5 rounded-full bg-light-surface-variant dark:bg-dark-surface-variant overflow-hidden">
                <div className={cn('h-full', stage.widthClass, stage.barColorClass)} />
              </div>
            </div>
          );
        })}
      </div>
    </section>
  );
}
