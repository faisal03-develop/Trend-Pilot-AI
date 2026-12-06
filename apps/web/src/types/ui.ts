export type ThemeMode = 'light' | 'dark';

export type CalendarViewMode = 'month' | 'week' | 'day';

export interface OverviewKpi {
  id: string;
  label: string;
  value: string;
  delta?: string;
  comparison: string;
  badgeText?: string;
  actionHref?: string;
  actionLabel?: string;
  sparklinePoints?: string;
}

export interface PipelineStageMetric {
  id: string;
  label: string;
  count: number;
  widthClass: string;
  icon: 'file-edit' | 'clock' | 'calendar-check' | 'check-circle-2';
  barColorClass: string;
  iconColorClass: string;
}

export interface CalendarSlotItem {
  id: string;
  draftId: string;
  dayOfMonth: number;
  monthLabel: string;
  dateLabel: string;
  timeLabel: string;
  title: string;
  shortLabel: string;
  format: 'text' | 'image' | 'carousel';
  status: 'published' | 'draft' | 'scheduled' | 'info';
}
