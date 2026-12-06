'use client';

import Link from 'next/link';
import { CheckCircle2, Send, X } from 'lucide-react';
import { Button } from '@/components/ui/button';
import { StatusBanner } from '@/components/feedback/status-banner';
import { ROUTES } from '@/lib/constants/routes';
import type { PublishStage } from '@/features/publishing/use-publish-now';
import type { SocialAccount } from '@/services/integrations.service';

function progressLabel(stage: PublishStage): string {
  switch (stage) {
    case 'saving':
      return 'Saving the exact content…';
    case 'submitting':
      return 'Creating the approval record…';
    case 'approving':
      return 'Recording explicit approval…';
    case 'publishing':
      return 'Publishing to LinkedIn…';
    default:
      return 'Publish now';
  }
}

export function PublishNowModal({
  open,
  onClose,
  onConfirm,
  stage,
  error,
  account,
  checkingAccount,
  title,
  preview,
  publishedUrl,
  requiresReconciliation = false,
}: {
  open: boolean;
  onClose: () => void;
  onConfirm: () => void;
  stage: PublishStage;
  error: string | null;
  account: SocialAccount | null;
  checkingAccount: boolean;
  title: string;
  preview: string;
  publishedUrl: string | null;
  requiresReconciliation?: boolean;
}) {
  if (!open) return null;

  const busy =
    stage === 'saving' ||
    stage === 'submitting' ||
    stage === 'approving' ||
    stage === 'publishing';
  const published = stage === 'published';

  return (
    <div
      role="dialog"
      aria-modal="true"
      aria-label="Publish now"
      className="fixed inset-0 z-50 flex items-center justify-center p-4 bg-light-on-surface/40 dark:bg-black/60"
      onClick={busy ? undefined : onClose}
    >
      <div
        className="w-full max-w-lg rounded border border-light-outline-variant bg-light-surface-container-lowest dark:border-dark-outline-variant dark:bg-dark-surface-container-lowest p-5 flex flex-col gap-4"
        onClick={(event) => event.stopPropagation()}
      >
        <div className="flex items-center justify-between pb-3 border-b border-light-outline-variant dark:border-dark-outline-variant">
          <h3 className="font-headline text-headline-sm text-light-on-surface dark:text-dark-on-surface">
            {published ? 'Published' : 'Publish now'}
          </h3>
          <button
            type="button"
            aria-label="Close publish dialog"
            onClick={onClose}
            disabled={busy}
            className="text-light-outline dark:text-dark-outline hover:text-light-on-surface dark:hover:text-dark-on-surface disabled:opacity-45"
          >
            <X className="w-4 h-4" aria-hidden="true" />
          </button>
        </div>

        {published ? (
          <div className="flex flex-col gap-4">
            <div className="p-4 rounded-sm bg-success-container text-on-success-container flex items-start gap-2.5">
              <CheckCircle2 className="w-5 h-5 shrink-0 mt-0.5" aria-hidden="true" />
              <div className="flex flex-col gap-1">
                <span className="font-label text-label-lg">This post is live on LinkedIn</span>
                <p className="font-body text-body-sm">
                  The exact content you reviewed was approved and published to the connected profile.
                </p>
              </div>
            </div>

            {publishedUrl ? (
              <a
                href={publishedUrl}
                target="_blank"
                rel="noreferrer"
                className="font-label text-label-lg text-light-secondary dark:text-dark-secondary hover:underline break-all"
              >
                {publishedUrl}
              </a>
            ) : null}

            <div className="flex flex-wrap items-center justify-end gap-2">
              <Link
                href={ROUTES.published}
                className="px-4 py-2 rounded-sm border border-light-outline-variant dark:border-dark-outline-variant font-label text-label-lg text-light-on-surface dark:text-dark-on-surface"
              >
                View Published Posts
              </Link>
              <Button variant="primary" onClick={onClose}>
                Done
              </Button>
            </div>
          </div>
        ) : (
          <>
            <div className="p-3.5 rounded-sm bg-warning-container text-on-warning-container flex items-start gap-2.5">
              <Send className="w-4 h-4 shrink-0 mt-0.5" aria-hidden="true" />
              <p className="font-body text-body-sm">
                This posts immediately to{' '}
                <strong>{account?.display_name ?? 'your connected LinkedIn account'}</strong>. It cannot
                be undone from TrendPilot, so check the preview before continuing.
              </p>
            </div>

            <div className="flex flex-col gap-1">
              <span className="font-label text-label-md text-light-outline dark:text-dark-outline">
                {title}
              </span>
              <div className="max-h-56 overflow-y-auto p-3 rounded-sm border border-light-outline-variant bg-light-surface dark:border-dark-outline-variant dark:bg-dark-surface">
                <p className="font-body text-body-sm text-light-on-surface dark:text-dark-on-surface whitespace-pre-line">
                  {preview}
                </p>
              </div>
            </div>

            {checkingAccount ? (
              <p className="font-body text-body-sm text-light-outline dark:text-dark-outline">
                Checking your connected account…
              </p>
            ) : null}

            {error ? <StatusBanner tone="warning" title="Publishing blocked" message={error} /> : null}

            {!account && !checkingAccount ? (
              <Link
                href={ROUTES.settingsSocialAccounts}
                className="font-label text-label-lg text-light-secondary dark:text-dark-secondary hover:underline"
              >
                Connect a LinkedIn account
              </Link>
            ) : null}

            <div className="pt-3 border-t border-light-outline-variant dark:border-dark-outline-variant flex flex-wrap items-center justify-end gap-2">
              <Button variant="secondary" onClick={onClose} disabled={busy}>
                Cancel
              </Button>
              <Button
                variant="accent"
                onClick={onConfirm}
                disabled={busy || checkingAccount || !account || requiresReconciliation}
              >
                <Send className="w-3.5 h-3.5" aria-hidden="true" />
                <span>
                  {requiresReconciliation
                    ? 'Check LinkedIn first'
                    : busy
                      ? progressLabel(stage)
                      : 'Publish now'}
                </span>
              </Button>
            </div>
          </>
        )}
      </div>
    </div>
  );
}
