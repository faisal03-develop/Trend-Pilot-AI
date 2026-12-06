export type ISODateString = string;

export type PlatformType = 'linkedin' | 'x';

export type ContentFormat = 'text' | 'image' | 'carousel';

export type LifecycleStage = 'emerging' | 'growing' | 'peaking' | 'declining';

export type DraftStatus =
  | 'draft'
  | 'awaiting_approval'
  | 'approved'
  | 'scheduled'
  | 'published'
  | 'rejected';

export interface PaginatedResponse<T> {
  items: T[];
  total: number;
  page: number;
  pageSize: number;
}
