'use client';

import Link from 'next/link';
import type { CalendarSlotItem } from '@/types';
import { Badge } from '@/components/ui/badge';
import { FORMAT_LABELS } from '@/lib/constants/design';
import { ROUTES } from '@/lib/constants/routes';

export function PublishingTimeline({
  slots,
  onReschedule,
  onCancel,
}: {
  slots: CalendarSlotItem[];
  onReschedule: (slotId: string) => void;
  onCancel: (slotId: string) => void;
}) {
  const upcoming = slots.filter(
    (s) => s.status === 'scheduled' || s.status === 'info',
  );

  return (
    <aside
      aria-label="Upcoming publishing timeline"
      className="xl:col-span-4 rounded border border-light-outline-variant bg-light-surface-container-lowest dark:border-dark-outline-variant dark:bg-dark-surface-container-lowest p-5 flex flex-col gap-4"
    >
      <div className="flex items-center justify-between pb-3 border-b border-light-outline-variant dark:border-dark-outline-variant">
        <h2 className="font-headline text-headline-sm text-light-on-surface dark:text-dark-on-surface">
          Publishing Timeline
        </h2>
        <span className="font-label text-label-sm text-light-outline dark:text-dark-outline">
          Scheduled queue
        </span>
      </div>

      <div className="flex flex-col gap-3">
        {upcoming.map((slot) => (
          <div
            key={slot.id}
            className="p-3.5 rounded-sm border border-light-outline-variant dark:border-dark-outline-variant flex flex-col gap-2"
          >
            <div className="flex items-center justify-between">
              <span className="font-mono text-mono-sm text-light-secondary dark:text-dark-secondary tabular-nums">
                {slot.dateLabel}
              </span>
              <Badge
                variant={
                  slot.format === 'carousel'
                    ? 'info'
                    : slot.format === 'text'
                      ? 'numeric'
                      : 'neutral'
                }
              >
                {FORMAT_LABELS[slot.format]}
              </Badge>
            </div>
            <p className="font-body text-body-sm text-light-on-surface dark:text-dark-on-surface font-medium">
              {slot.title}
            </p>
            <div className="flex items-center gap-3 pt-1">
              <Link
                href={ROUTES.contentStudioDraft(slot.draftId)}
                className="font-label text-label-md text-light-on-surface-variant dark:text-dark-on-surface-variant hover:underline"
              >
                Edit
              </Link>
              <button
                type="button"
                onClick={() => onReschedule(slot.id)}
                className="font-label text-label-md text-light-secondary dark:text-dark-secondary hover:underline"
              >
                Reschedule
              </button>
              <button
                type="button"
                onClick={() => onCancel(slot.id)}
                className="font-label text-label-md text-light-error dark:text-dark-error hover:underline"
              >
                Cancel
              </button>
            </div>
          </div>
        ))}
      </div>
    </aside>
  );
}
