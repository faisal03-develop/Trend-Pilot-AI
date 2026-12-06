'use client';

import { useState } from 'react';
import Link from 'next/link';
import { useRouter } from 'next/navigation';
import { PageHeader } from '@/components/layout/page-header';
import { StatusBanner } from '@/components/feedback/status-banner';
import { EmptyState } from '@/components/feedback/empty-state';
import { PublishNowModal } from '@/components/modals/publish-now-modal';
import { ApprovalQueueItemCard, ApprovalReviewPanel } from '@/components/approvals';
import { toWritingStyle, usePublishNow } from '@/features/publishing/use-publish-now';
import { ROUTES } from '@/lib/constants/routes';
import { useContentStore } from '@/stores/content.store';

const UUID_PATTERN =
  /^[0-9a-f]{8}-[0-9a-f]{4}-[0-9a-f]{4}-[0-9a-f]{4}-[0-9a-f]{12}$/i;

export function ApprovalQueueView() {
  const router = useRouter();
  const publisher = usePublishNow();
  const drafts = useContentStore((s) => s.drafts);
  const approveAndSchedule = useContentStore((s) => s.approveAndSchedule);
  const rejectDraft = useContentStore((s) => s.rejectDraft);

  const pendingDrafts = drafts.filter((d) => d.status === 'awaiting_approval');
  const [selectedId, setSelectedId] = useState<string>(pendingDrafts[0]?.id ?? '');
  const [publishOpen, setPublishOpen] = useState(false);

  const activeDraft =
    pendingDrafts.find((d) => d.id === selectedId) ?? pendingDrafts[0];

  function handleApprove(draftId: string, goToCalendar = false) {
    approveAndSchedule(draftId, 'Dec 10 · 09:00');
    if (goToCalendar) {
      router.push(ROUTES.calendar);
    }
  }

  async function handleOpenPublish() {
    if (!activeDraft) return;
    publisher.reset();
    setPublishOpen(true);
    await publisher.loadAccount();
  }

  async function handleConfirmPublish() {
    if (!activeDraft || !publisher.account) return;
    await publisher.publish(
      {
        contentId: UUID_PATTERN.test(activeDraft.id) ? activeDraft.id : null,
        title: activeDraft.title,
        body: activeDraft.body,
        format: activeDraft.format,
        contentAngle: activeDraft.angle,
        suggestedAudience: activeDraft.targetAudience,
        writingStyle: toWritingStyle(activeDraft.tone),
      },
      publisher.account,
    );
  }

  return (
    <div className="flex flex-col gap-gutter-lg">
      <PageHeader
        title="Approval Queue"
        description="Review your AI-generated content before it goes live."
        actions={
          <StatusBanner
            tone="neutral"
            message="Explicit approval required — auto-publishing is disabled."
          />
        }
      />

      {publisher.stage === 'published' ? (
        <StatusBanner
          tone="info"
          title="Published to LinkedIn"
          message={
            publisher.publishedUrl
              ? `This post is live at ${publisher.publishedUrl}`
              : 'This post is live on your connected LinkedIn profile.'
          }
        />
      ) : null}

      {pendingDrafts.length === 0 ? (
        <EmptyState
          title="All drafts reviewed"
          description="There are no posts awaiting explicit sign-off right now. Create a new draft in Content Studio or inspect your Content Calendar."
          action={
            <div className="flex items-center gap-2">
              <Link
                href={ROUTES.contentStudio}
                className="px-4 py-2 rounded-sm bg-light-primary text-light-on-primary dark:bg-dark-primary dark:text-dark-on-primary font-label text-label-lg"
              >
                Open Content Studio
              </Link>
              <Link
                href={ROUTES.calendar}
                className="px-4 py-2 rounded-sm border border-light-outline-variant dark:border-dark-outline-variant font-label text-label-lg text-light-on-surface dark:text-dark-on-surface"
              >
                View Calendar
              </Link>
            </div>
          }
        />
      ) : (
        <section className="grid grid-cols-1 xl:grid-cols-12 gap-gutter-lg items-start">
          <div className="xl:col-span-5 flex flex-col gap-gutter-md">
            {pendingDrafts.map((draft) => (
              <ApprovalQueueItemCard
                key={draft.id}
                draft={draft}
                selected={activeDraft?.id === draft.id}
                onSelect={() => setSelectedId(draft.id)}
                onApprove={() => handleApprove(draft.id, false)}
              />
            ))}
          </div>

          <div className="xl:col-span-7">
            {activeDraft ? (
              <ApprovalReviewPanel
                draft={activeDraft}
                onApprove={() => handleApprove(activeDraft.id, true)}
                onReject={() => rejectDraft(activeDraft.id)}
                onPublishNow={handleOpenPublish}
                publishing={publisher.busy}
              />
            ) : null}
          </div>
        </section>
      )}

      <PublishNowModal
        open={publishOpen}
        onClose={() => {
          if (!publisher.busy) setPublishOpen(false);
        }}
        onConfirm={handleConfirmPublish}
        stage={publisher.stage}
        error={publisher.error}
        account={publisher.account}
        checkingAccount={publisher.checkingAccount}
        title={activeDraft?.title ?? 'Untitled draft'}
        preview={activeDraft?.body ?? ''}
        publishedUrl={publisher.publishedUrl}
        requiresReconciliation={publisher.requiresReconciliation}
      />
    </div>
  );
}
