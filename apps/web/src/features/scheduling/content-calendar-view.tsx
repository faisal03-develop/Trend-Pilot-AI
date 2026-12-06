'use client';

import { useState } from 'react';
import Link from 'next/link';
import { Plus } from 'lucide-react';
import type { CalendarViewMode } from '@/types';
import { PageHeader } from '@/components/layout/page-header';
import { Tabs } from '@/components/ui/tabs';
import { CalendarGrid, PublishingTimeline } from '@/components/calendar';
import { ROUTES } from '@/lib/constants/routes';
import { useContentStore } from '@/stores/content.store';

export function ContentCalendarView() {
  const [viewMode, setViewMode] = useState<CalendarViewMode>('month');
  const [selectedDay, setSelectedDay] = useState(3);

  const slots = useContentStore((s) => s.calendarSlots);
  const cancelCalendarSlot = useContentStore((s) => s.cancelCalendarSlot);
  const rescheduleCalendarSlot = useContentStore((s) => s.rescheduleCalendarSlot);

  function handleReschedule(slotId: string) {
    const target = slots.find((s) => s.id === slotId);
    const nextDay = target ? Math.min(13, target.dayOfMonth + 1) : 10;
    rescheduleCalendarSlot(slotId, nextDay, '10:30');
  }

  return (
    <div className="flex flex-col gap-gutter-lg">
      <PageHeader
        title="Content Calendar"
        description="Plan and organize your publishing schedule."
        actions={
          <>
            <Tabs<CalendarViewMode>
              ariaLabel="Calendar views"
              value={viewMode}
              onChange={setViewMode}
              options={[
                { id: 'month', label: 'Month' },
                { id: 'week', label: 'Week' },
                { id: 'day', label: 'Day' },
              ]}
            />
            <Link
              href={ROUTES.contentStudio}
              className="inline-flex items-center gap-1.5 px-4 py-2 rounded-sm bg-light-primary text-light-on-primary dark:bg-dark-primary dark:text-dark-on-primary hover:bg-light-primary-container dark:hover:bg-dark-primary-container font-label text-label-lg"
            >
              <Plus className="w-4 h-4" aria-hidden="true" />
              <span>Schedule Post</span>
            </Link>
          </>
        }
      />

      <section className="grid grid-cols-1 xl:grid-cols-12 gap-gutter-lg items-start">
        <CalendarGrid
          viewMode={viewMode}
          slots={slots}
          selectedDay={selectedDay}
          onSelectDay={setSelectedDay}
        />

        <PublishingTimeline
          slots={slots}
          onReschedule={handleReschedule}
          onCancel={cancelCalendarSlot}
        />
      </section>
    </div>
  );
}
