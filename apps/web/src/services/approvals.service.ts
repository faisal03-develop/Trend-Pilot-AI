import type { ApprovalDecisionRequest, ApprovalDecisionResult } from '@trendpilot/contracts';
import { env } from '@/config/env';
import { API_ENDPOINTS, apiRequest } from '@/lib/api';

interface PageResponse<T> {
  items: T[];
  total: number;
  page: number;
  page_size: number;
  pages: number;
}

interface BackendApproval {
  id: string;
  content_post_id: string;
  status: string;
}

export interface PendingApproval {
  id: string;
  contentId: string;
}

export async function submitApprovalDecision(
  req: ApprovalDecisionRequest,
): Promise<ApprovalDecisionResult> {
  if (!env.useMockData) {
    const endpoint =
      req.decision === 'approve'
        ? API_ENDPOINTS.approvalApprove(req.draftId)
        : API_ENDPOINTS.approvalReject(req.draftId);
    await apiRequest(endpoint, {
      method: 'POST',
      body: JSON.stringify({ comment: req.note }),
    });
  }
  return {
    draftId: req.draftId,
    status: req.decision === 'approve' ? 'scheduled' : 'rejected',
    decidedAt: new Date().toISOString(),
  };
}

export async function findPendingApprovalForContent(
  contentId: string,
): Promise<PendingApproval | null> {
  const page = await apiRequest<PageResponse<BackendApproval>>(
    `${API_ENDPOINTS.approvals}?status=pending&page_size=100`,
  );
  const match = page.items.find((item) => item.content_post_id === contentId);
  return match ? { id: match.id, contentId: match.content_post_id } : null;
}

export async function approveApproval(approvalId: string, comment?: string): Promise<void> {
  await apiRequest(API_ENDPOINTS.approvalApprove(approvalId), {
    method: 'POST',
    body: JSON.stringify({ comment: comment ?? null }),
  });
}
