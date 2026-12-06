import type { DraftStatus, ISODateString } from './common';

export interface ApprovalDecisionRequest {
  draftId: string;
  decision: 'approve' | 'reject';
  scheduledAt?: ISODateString;
  note?: string;
}

export interface ApprovalDecisionResult {
  draftId: string;
  status: DraftStatus;
  decidedAt: ISODateString;
}
