import type { ApprovalDecisionRequest, ApprovalDecisionResult } from '@trendpilot/contracts';
import { env } from '@/config/env';
import { API_ENDPOINTS, apiRequest } from '@/lib/api';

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
