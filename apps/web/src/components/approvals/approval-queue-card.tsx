'use client';

import Link from 'next/link';
import type { ContentDraft } from '@trendpilot/contracts';
import { Badge } from '@/components/ui/badge';
import { FORMAT_LABELS } from '@/lib/constants/design';
import { ROUTES } from '@/lib/constants/routes';
import { cn } from '@/lib/utils';

export function ApprovalQueueItemCard({
  draft,
  selected,
  onSelect,
  onApprove,
}: {
  draft: ContentDraft;
  selected: boolean;
  onSelect: () => void;
  onApprove: () => void;
}) {
  const formatText =
    draft.format === 'carousel' && draft.slides?.length
      ? `Carousel · ${draft.slides.length} slides`
      : FORMAT_LABELS[draft.format];

  return (
    <article
      onClick={onSelect}
      className={cn(
        'rounded border bg-light-surface-container-lowest dark:bg-dark-surface-container-lowest p-4 flex flex-col gap-3 cursor-pointer transition-colors duration-state-change',
        selected
          ? 'border-light-secondary dark:border-dark-secondary'
          : 'border-light-outline-variant dark:border-dark-outline-variant hover:border-light-secondary dark:hover:border-dark-secondary',
      )}
    >
      <div className="flex items-center justify-between gap-2">
        <div className="flex items-center gap-2 min-w-0">
          <Badge variant={draft.format === 'text' ? 'neutral' : 'info'}>
            {formatText}
          </Badge>
          <span className="font-label text-label-md text-light-outline dark:text-dark-outline truncate">
            {draft.trendTitle}
          </span>
        </div>
        <span className="font-mono text-mono-sm text-light-success-text dark:text-dark-success-text tabular-nums shrink-0">
          {draft.qualityScore}/100
        </span>
      </div>

      <p className="font-body text-body-md text-light-on-surface dark:text-dark-on-surface font-medium line-clamp-2">
        {draft.body.split('\n')[0]}
      </p>

      <div className="flex items-center justify-between pt-2 border-t border-light-outline-variant dark:border-dark-outline-variant">
        <span className="font-body text-body-sm text-light-outline dark:text-dark-outline tabular-nums">
          {draft.createdLabel}
        </span>
        <div className="flex items-center gap-2" onClick={(e) => e.stopPropagation()}>
          <Link
            href={ROUTES.contentStudioDraft(draft.id)}
            className="px-2.5 py-1 rounded-xs border border-light-outline-variant dark:border-dark-outline-variant font-label text-label-md text-light-on-surface dark:text-dark-on-surface hover:bg-light-surface-container-low dark:hover:bg-dark-surface-container-low"
          >
            Edit
          </Link>
          <button
            type="button"
            onClick={onApprove}
            className="px-2.5 py-1 rounded-xs bg-light-primary text-light-on-primary dark:bg-dark-primary dark:text-dark-on-primary font-label text-label-md hover:bg-light-primary-container dark:hover:bg-dark-primary-container"
          >
            Approve
          </button>
        </div>
      </div>
    </article>
  );
}
