'use client';

import Link from 'next/link';
import { Check, Send, X } from 'lucide-react';
import type { ContentDraft } from '@trendpilot/contracts';
import { Badge } from '@/components/ui/badge';
import { Button } from '@/components/ui/button';
import { StatusBanner } from '@/components/feedback/status-banner';
import { FORMAT_LABELS } from '@/lib/constants/design';
import { ROUTES } from '@/lib/constants/routes';

export function ApprovalReviewPanel({
  draft,
  onApprove,
  onReject,
  onPublishNow,
  publishing = false,
}: {
  draft: ContentDraft;
  onApprove: () => void;
  onReject: () => void;
  onPublishNow: () => void;
  publishing?: boolean;
}) {
  return (
    <div className="rounded border border-light-outline-variant bg-light-surface-container-lowest dark:border-dark-outline-variant dark:bg-dark-surface-container-lowest p-6 flex flex-col gap-5">
      <header className="flex flex-wrap items-center justify-between gap-3 pb-4 border-b border-light-outline-variant dark:border-dark-outline-variant">
        <div className="flex flex-col gap-0.5">
          <span className="font-label text-label-md text-light-secondary dark:text-dark-secondary">
            Reviewing Draft · LinkedIn {FORMAT_LABELS[draft.format]}
          </span>
          <h2 className="font-headline text-headline-md text-light-on-surface dark:text-dark-on-surface">
            {draft.title}
          </h2>
        </div>
        <Badge variant="warning">Awaiting Approval</Badge>
      </header>

      {draft.factualWarning ? (
        <StatusBanner
          tone="warning"
          title="Factual Verification Check"
          message={draft.factualWarning}
        />
      ) : null}

      <div className="p-4 rounded-sm border border-light-outline-variant bg-light-surface dark:border-dark-outline-variant dark:bg-dark-surface flex flex-col gap-3">
        <p className="font-body text-body-md text-light-on-surface dark:text-dark-on-surface whitespace-pre-line">
          {draft.body}
        </p>
      </div>

      {draft.imageUrl ? (
        <div className="flex flex-col gap-2">
          <span className="font-label text-label-md text-light-on-surface-variant dark:text-dark-on-surface-variant">
            Attached Media Preview
          </span>
          <div className="rounded-sm overflow-hidden border border-light-outline-variant dark:border-dark-outline-variant">
            <img
              src={draft.imageUrl}
              alt="Attached post diagram preview"
              className="w-full h-48 object-cover"
            />
          </div>
        </div>
      ) : null}

      <div className="grid grid-cols-1 md:grid-cols-2 gap-4">
        <div className="p-3.5 rounded-sm bg-light-surface-container-low dark:bg-dark-surface-container-low flex flex-col gap-2">
          <span className="font-label text-label-md text-light-on-surface dark:text-dark-on-surface">
            Supporting Sources
          </span>
          {draft.supportingSources.length > 0 ? (
            draft.supportingSources.map((src) => (
              <a
                key={src.label}
                href={src.href}
                target="_blank"
                rel="noreferrer"
                className="font-body text-body-sm text-light-secondary dark:text-dark-secondary hover:underline truncate"
              >
                {src.label}
              </a>
            ))
          ) : (
            <span className="font-body text-body-sm text-light-outline dark:text-dark-outline">
              Derived from workspace trend summary
            </span>
          )}
        </div>

        <div className="p-3.5 rounded-sm bg-light-surface-container-low dark:bg-dark-surface-container-low flex flex-col gap-2">
          <span className="font-label text-label-md text-light-on-surface dark:text-dark-on-surface">
            Edit History &amp; AI Notes
          </span>
          <span className="font-body text-body-sm text-light-on-surface-variant dark:text-dark-on-surface-variant">
            {draft.versionNote}
          </span>
          <span className="font-body text-body-sm text-light-outline dark:text-dark-outline">
            Target: {draft.targetAudience}
          </span>
        </div>
      </div>

      <footer className="pt-4 border-t border-light-outline-variant dark:border-dark-outline-variant flex flex-wrap items-center justify-between gap-3">
        <Button variant="destructive" onClick={onReject}>
          <X className="w-4 h-4" aria-hidden="true" />
          <span>Reject</span>
        </Button>

        <div className="flex items-center gap-2">
          <Link
            href={ROUTES.contentStudioDraft(draft.id)}
            className="inline-flex items-center gap-1.5 px-4 py-2 rounded-sm bg-light-surface-container-lowest dark:bg-dark-surface-container-lowest border border-light-outline-variant dark:border-dark-outline-variant text-light-on-surface dark:text-dark-on-surface hover:bg-light-surface-container-low dark:hover:bg-dark-surface-container-low font-label text-label-lg"
          >
            Edit in Studio
          </Link>
          <Button variant="secondary" onClick={onApprove}>
            <Check className="w-4 h-4" aria-hidden="true" />
            <span>Approve &amp; Schedule</span>
          </Button>
          <Button variant="accent" onClick={onPublishNow} disabled={publishing}>
            <Send className="w-4 h-4" aria-hidden="true" />
            <span>{publishing ? 'Publishing…' : 'Publish Now'}</span>
          </Button>
        </div>
      </footer>
    </div>
  );
}
