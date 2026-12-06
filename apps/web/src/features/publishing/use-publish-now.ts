'use client';

import { useCallback, useMemo, useState } from 'react';
import type { ContentFormat } from '@trendpilot/contracts';
import { approveApproval, findPendingApprovalForContent } from '@/services/approvals.service';
import { createDraft, submitDraftForReview, updateDraft } from '@/services/content.service';
import { listSocialAccounts, type SocialAccount } from '@/services/integrations.service';
import { publishNow, type PublishNowResponse } from '@/services/publishing.service';

export type PublishStage =
  | 'idle'
  | 'saving'
  | 'submitting'
  | 'approving'
  | 'publishing'
  | 'published'
  | 'error';

export interface PublishNowInput {
  contentId?: string | null;
  title: string;
  body: string;
  format: ContentFormat;
  contentAngle?: string;
  suggestedAudience?: string;
  writingStyle?: string;
}

export interface PublishNowResult {
  contentId: string;
  response: PublishNowResponse | null;
}

const BUSY_STAGES: PublishStage[] = ['saving', 'submitting', 'approving', 'publishing'];

export function toWritingStyle(tone: string): string {
  const normalized = tone.toLowerCase().replace(/\s+/g, '_');
  if (normalized === 'opinionated') return 'thought_leadership';
  return ['professional', 'educational', 'conversational', 'analytical', 'thought_leadership'].includes(
    normalized,
  )
    ? normalized
    : 'professional';
}

async function waitForPendingApproval(contentId: string) {
  for (let attempt = 0; attempt < 8; attempt += 1) {
    const approval = await findPendingApprovalForContent(contentId);
    if (approval) return approval;
    await new Promise((resolve) => setTimeout(resolve, 250));
  }
  return null;
}

function errorMessage(error: unknown): string {
  return error instanceof Error ? error.message : 'Something went wrong while publishing.';
}

export function usePublishNow() {
  const [stage, setStage] = useState<PublishStage>('idle');
  const [error, setError] = useState<string | null>(null);
  const [account, setAccount] = useState<SocialAccount | null>(null);
  const [checkingAccount, setCheckingAccount] = useState(false);
  const [publishedUrl, setPublishedUrl] = useState<string | null>(null);
  const [publishedJobId, setPublishedJobId] = useState<string | null>(null);
  const [requiresReconciliation, setRequiresReconciliation] = useState(false);

  const busy = BUSY_STAGES.includes(stage);

  const reset = useCallback(() => {
    setStage('idle');
    setError(null);
    setPublishedUrl(null);
    setPublishedJobId(null);
    setRequiresReconciliation(false);
  }, []);

  const loadAccount = useCallback(async (): Promise<SocialAccount | null> => {
    setCheckingAccount(true);
    setError(null);
    try {
      const accounts = await listSocialAccounts('linkedin');
      const connected = accounts.find((item) => item.status === 'connected') ?? null;
      setAccount(connected);
      if (!connected) {
        setError(
          'No connected LinkedIn account. Connect one under Settings → Integrations → Connected Accounts.',
        );
      }
      return connected;
    } catch (loadError) {
      setError(errorMessage(loadError));
      return null;
    } finally {
      setCheckingAccount(false);
    }
  }, []);

  const publish = useCallback(
    async (input: PublishNowInput, socialAccount: SocialAccount): Promise<PublishNowResult | null> => {
      if (requiresReconciliation) {
        setError(
          'The previous result is ambiguous. Check your LinkedIn profile before publishing again, so you do not create a duplicate post.',
        );
        return null;
      }
      setError(null);
      setPublishedUrl(null);
      setPublishedJobId(null);
      setRequiresReconciliation(false);
      let contentId = input.contentId ?? null;
      try {
        setStage('saving');
        if (contentId) {
          await updateDraft(contentId, {
            title: input.title,
            body: input.body,
            contentAngle: input.contentAngle,
            suggestedAudience: input.suggestedAudience,
            changeSummary: 'Edited before instant publish',
          });
        } else {
          const created = await createDraft({
            title: input.title,
            body: input.body,
            format: input.format,
            contentAngle: input.contentAngle,
            suggestedAudience: input.suggestedAudience,
            writingStyle: input.writingStyle,
          });
          contentId = created.id;
        }

        setStage('submitting');
        await submitDraftForReview(contentId);

        setStage('approving');
        const approval = await waitForPendingApproval(contentId);
        if (!approval) {
          throw new Error('The review request was created but could not be found. Please try again.');
        }
        await approveApproval(approval.id, 'Approved via Publish now');

        setStage('publishing');
        const response = await publishNow({
          contentId,
          socialAccountId: socialAccount.id,
        });

        if (response.status === 'published') {
          setStage('published');
          setPublishedUrl(response.published_post?.post_url ?? null);
          setPublishedJobId(response.job_id);
          return { contentId, response };
        }

        setStage('error');
        if (response.status === 'needs_reconciliation') {
          setRequiresReconciliation(true);
          setError(
            'LinkedIn did not confirm the result. Check your LinkedIn profile before retrying, so you do not create a duplicate post.',
          );
        } else {
          setError(response.message || `Publishing ended with status: ${response.status}`);
        }
        return { contentId, response };
      } catch (publishError) {
        setStage('error');
        setError(errorMessage(publishError));
        // Preserve the draft id when one was created so a retry does not
        // create a duplicate content post.
        return contentId ? { contentId, response: null } : null;
      }
    },
    [requiresReconciliation],
  );

  return useMemo(
    () => ({
      stage,
      busy,
      error,
      account,
      checkingAccount,
      publishedUrl,
      publishedJobId,
      requiresReconciliation,
      loadAccount,
      publish,
      reset,
    }),
    [
      stage,
      busy,
      error,
      account,
      checkingAccount,
      publishedUrl,
      publishedJobId,
      requiresReconciliation,
      loadAccount,
      publish,
      reset,
    ],
  );
}
