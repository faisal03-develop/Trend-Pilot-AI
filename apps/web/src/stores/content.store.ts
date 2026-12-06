import { create } from 'zustand';
import type { ContentDraft } from '@trendpilot/contracts';
import type { CalendarSlotItem } from '@/types';
import { CALENDAR_SLOTS, INITIAL_DRAFTS } from '@/services/mock-data';

interface ContentState {
  drafts: ContentDraft[];
  calendarSlots: CalendarSlotItem[];
  updateDraft: (draftId: string, patch: Partial<ContentDraft>) => void;
  submitForApproval: (draftId: string, newDraft?: Partial<ContentDraft>) => string;
  approveAndSchedule: (draftId: string, dateLabel?: string) => void;
  rejectDraft: (draftId: string) => void;
  cancelCalendarSlot: (slotId: string) => void;
  rescheduleCalendarSlot: (slotId: string, dayOfMonth: number, timeLabel: string) => void;
}

export const useContentStore = create<ContentState>((set, get) => ({
  drafts: INITIAL_DRAFTS,
  calendarSlots: CALENDAR_SLOTS,

  updateDraft: (draftId, patch) =>
    set((state) => ({
      drafts: state.drafts.map((d) => (d.id === draftId ? { ...d, ...patch } : d)),
    })),

  submitForApproval: (draftId, newDraft) => {
    const existing = get().drafts.find((d) => d.id === draftId);
    if (existing) {
      set((state) => ({
        drafts: state.drafts.map((d) =>
          d.id === draftId
            ? { ...d, ...newDraft, status: 'awaiting_approval', createdLabel: 'Just now' }
            : d,
        ),
      }));
      return draftId;
    }
    const createdId = `draft-${Date.now()}`;
    const base = INITIAL_DRAFTS[0];
    const created: ContentDraft = {
      ...base,
      ...newDraft,
      id: createdId,
      status: 'awaiting_approval',
      createdLabel: 'Just now',
    };
    set((state) => ({ drafts: [created, ...state.drafts] }));
    return createdId;
  },

  approveAndSchedule: (draftId, dateLabel = 'Dec 10 · 09:00') =>
    set((state) => {
      const target = state.drafts.find((d) => d.id === draftId);
      const nextDrafts = state.drafts.map((d) =>
        d.id === draftId
          ? {
              ...d,
              status: 'scheduled' as const,
              scheduledLabel: dateLabel,
              versionNote: `Approved · Scheduled ${dateLabel}`,
            }
          : d,
      );
      if (!target) return { drafts: nextDrafts };

      const existsInCal = state.calendarSlots.some((s) => s.draftId === draftId);
      const nextSlots = existsInCal
        ? state.calendarSlots.map((s) =>
            s.draftId === draftId
              ? { ...s, status: 'scheduled' as const, dateLabel }
              : s,
          )
        : [
            ...state.calendarSlots,
            {
              id: `cal-${Date.now()}`,
              draftId,
              dayOfMonth: 10,
              monthLabel: 'Dec',
              dateLabel,
              timeLabel: '09:00',
              title: target.title,
              shortLabel: `09:00 · ${target.trendTitle}`,
              format: target.format,
              status: 'scheduled' as const,
            },
          ];
      return { drafts: nextDrafts, calendarSlots: nextSlots };
    }),

  rejectDraft: (draftId) =>
    set((state) => ({
      drafts: state.drafts.map((d) =>
        d.id === draftId ? { ...d, status: 'rejected' as const } : d,
      ),
    })),

  cancelCalendarSlot: (slotId) =>
    set((state) => ({
      calendarSlots: state.calendarSlots.filter((s) => s.id !== slotId),
    })),

  rescheduleCalendarSlot: (slotId, dayOfMonth, timeLabel) =>
    set((state) => ({
      calendarSlots: state.calendarSlots.map((s) =>
        s.id === slotId
          ? {
              ...s,
              dayOfMonth,
              timeLabel,
              dateLabel: `Dec ${dayOfMonth} · ${timeLabel}`,
              shortLabel: `${timeLabel} · ${s.shortLabel.split('·')[1]?.trim() ?? s.title}`,
              status: 'scheduled',
            }
          : s,
      ),
    })),
}));
