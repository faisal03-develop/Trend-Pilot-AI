'use client';

import { ChevronLeft, ChevronRight } from 'lucide-react';
import type { CalendarSlotItem, CalendarViewMode } from '@/types';
import { cn } from '@/lib/utils';

const CALENDAR_DAYS = [
  { label: '30', currentMonth: false, dayNumber: 30 },
  { label: '1', currentMonth: true, dayNumber: 1 },
  { label: '2', currentMonth: true, dayNumber: 2 },
  { label: '3', currentMonth: true, dayNumber: 3, isToday: true },
  { label: '4', currentMonth: true, dayNumber: 4 },
  { label: '5', currentMonth: true, dayNumber: 5 },
  { label: '6', currentMonth: true, dayNumber: 6 },
  { label: '7', currentMonth: true, dayNumber: 7 },
  { label: '8', currentMonth: true, dayNumber: 8 },
  { label: '9', currentMonth: true, dayNumber: 9 },
  { label: '10', currentMonth: true, dayNumber: 10 },
  { label: '11', currentMonth: true, dayNumber: 11 },
  { label: '12', currentMonth: true, dayNumber: 12 },
  { label: '13', currentMonth: true, dayNumber: 13 },
];

const SLOT_BADGE_CLASS: Record<CalendarSlotItem['status'], string> = {
  published: 'bg-success-container text-on-success-container',
  draft: 'bg-warning-container text-on-warning-container',
  scheduled:
    'bg-light-secondary-container text-light-on-secondary-container dark:bg-dark-secondary-container dark:text-dark-on-secondary-container',
  info: 'bg-info-container text-on-info-container',
};

export function CalendarGrid({
  viewMode,
  slots,
  selectedDay,
  onSelectDay,
}: {
  viewMode: CalendarViewMode;
  slots: CalendarSlotItem[];
  selectedDay: number;
  onSelectDay: (day: number) => void;
}) {
  const visibleDays =
    viewMode === 'month'
      ? CALENDAR_DAYS
      : viewMode === 'week'
        ? CALENDAR_DAYS.slice(0, 7)
        : CALENDAR_DAYS.filter((d) => d.currentMonth && d.dayNumber === selectedDay);

  return (
    <div className="xl:col-span-8 rounded border border-light-outline-variant bg-light-surface-container-lowest dark:border-dark-outline-variant dark:bg-dark-surface-container-lowest overflow-hidden">
      <div className="px-5 py-3.5 border-b border-light-outline-variant dark:border-dark-outline-variant flex items-center justify-between">
        <h2 className="font-headline text-headline-md text-light-on-surface dark:text-dark-on-surface">
          December 2026
        </h2>
        <div className="flex items-center gap-2">
          <button
            type="button"
            aria-label="Previous month"
            className="w-8 h-8 rounded-xs border border-light-outline-variant dark:border-dark-outline-variant inline-flex items-center justify-center text-light-on-surface-variant dark:text-dark-on-surface-variant hover:bg-light-surface-container-low dark:hover:bg-dark-surface-container-low"
          >
            <ChevronLeft className="w-4 h-4" aria-hidden="true" />
          </button>
          <button
            type="button"
            onClick={() => onSelectDay(3)}
            className="px-2.5 h-8 rounded-xs border border-light-outline-variant dark:border-dark-outline-variant font-label text-label-md text-light-on-surface dark:text-dark-on-surface"
          >
            Today
          </button>
          <button
            type="button"
            aria-label="Next month"
            className="w-8 h-8 rounded-xs border border-light-outline-variant dark:border-dark-outline-variant inline-flex items-center justify-center text-light-on-surface-variant dark:text-dark-on-surface-variant hover:bg-light-surface-container-low dark:hover:bg-dark-surface-container-low"
          >
            <ChevronRight className="w-4 h-4" aria-hidden="true" />
          </button>
        </div>
      </div>

      {viewMode === 'day' ? (
        <div className="p-5 flex flex-col gap-3">
          <span className="font-label text-label-lg text-light-on-surface dark:text-dark-on-surface">
            December {selectedDay}, 2026
          </span>
          {slots.filter((s) => s.dayOfMonth === selectedDay).length === 0 ? (
            <p className="font-body text-body-sm text-light-outline dark:text-dark-outline">
              No scheduled posts for this day.
            </p>
          ) : (
            slots
              .filter((s) => s.dayOfMonth === selectedDay)
              .map((slot) => (
                <div
                  key={slot.id}
                  className={cn(
                    'p-3 rounded-sm font-label text-label-md',
                    SLOT_BADGE_CLASS[slot.status],
                  )}
                >
                  {slot.dateLabel} — {slot.title}
                </div>
              ))
          )}
        </div>
      ) : (
        <div className="overflow-x-auto">
          <div className="min-w-[640px]">
            <div className="grid grid-cols-7 border-b border-light-outline-variant dark:border-dark-outline-variant bg-light-surface-container-low dark:bg-dark-surface-container-low">
              {['Mon', 'Tue', 'Wed', 'Thu', 'Fri', 'Sat', 'Sun'].map((day) => (
                <div
                  key={day}
                  className="px-3 py-2 text-center font-label text-label-md text-light-outline dark:text-dark-outline"
                >
                  {day}
                </div>
              ))}
            </div>

            <div className="grid grid-cols-7 divide-x divide-y divide-light-outline-variant dark:divide-dark-outline-variant">
              {visibleDays.map((cell) => {
                const daySlots = cell.currentMonth
                  ? slots.filter((s) => s.dayOfMonth === cell.dayNumber)
                  : [];

                return (
                  <div
                    key={`${cell.currentMonth ? 'cur' : 'prev'}-${cell.dayNumber}`}
                    onClick={() => cell.currentMonth && onSelectDay(cell.dayNumber)}
                    className={cn(
                      'min-h-[104px] p-2 flex flex-col gap-1.5 cursor-pointer',
                      !cell.currentMonth && 'bg-light-surface dark:bg-dark-surface',
                      cell.isToday && 'bg-light-surface-container-low dark:bg-dark-surface-container-low',
                    )}
                  >
                    {cell.isToday ? (
                      <span className="inline-flex items-center justify-center w-6 h-6 rounded-full bg-light-primary text-light-on-primary dark:bg-dark-primary dark:text-dark-on-primary font-mono text-mono-sm">
                        {cell.label}
                      </span>
                    ) : (
                      <span
                        className={cn(
                          'font-mono text-mono-sm',
                          cell.currentMonth
                            ? 'text-light-on-surface-variant dark:text-dark-on-surface-variant'
                            : 'text-light-outline dark:text-dark-outline',
                        )}
                      >
                        {cell.label}
                      </span>
                    )}

                    {daySlots.map((slot) => (
                      <div
                        key={slot.id}
                        className={cn(
                          'p-1.5 rounded-xs text-label-sm font-label truncate',
                          SLOT_BADGE_CLASS[slot.status],
                        )}
                      >
                        {slot.shortLabel}
                      </div>
                    ))}
                  </div>
                );
              })}
            </div>
          </div>
        </div>
      )}
    </div>
  );
}
