'use client';

import { useEffect, useState } from 'react';
import Link from 'next/link';
import type { ContentDraft } from '@trendpilot/contracts';
import { StatusBanner } from '@/components/feedback/status-banner';
import { EmptyState } from '@/components/feedback/empty-state';
import { ROUTES } from '@/lib/constants/routes';
import { getDraftById } from '@/services/content.service';
import { ContentStudioView } from './content-studio-view';

export function ContentStudioDraftView({ contentId }: { contentId: string }) {
  const [draft, setDraft] = useState<ContentDraft | null>(null);
  const [loading, setLoading] = useState(true);
  const [error, setError] = useState<string | null>(null);

  useEffect(() => {
    let active = true;
    getDraftById(contentId)
      .then((item) => {
        if (active) setDraft(item ?? null);
      })
      .catch((loadError: unknown) => {
        if (active) {
          setError(loadError instanceof Error ? loadError.message : 'Unable to load this draft');
        }
      })
      .finally(() => {
        if (active) setLoading(false);
      });
    return () => {
      active = false;
    };
  }, [contentId]);

  if (loading) {
    return (
      <p className="font-body text-body-sm text-light-outline dark:text-dark-outline">
        Loading draft…
      </p>
    );
  }

  if (error) {
    return <StatusBanner tone="warning" title="Draft unavailable" message={error} />;
  }

  if (!draft) {
    return (
      <EmptyState
        title="Draft not found"
        description="This draft may have been removed or is not available in this workspace."
        action={
          <Link
            href={ROUTES.contentStudio}
            className="font-label text-label-lg text-light-secondary dark:text-dark-secondary hover:underline"
          >
            Back to Content Studio
          </Link>
        }
      />
    );
  }

  return <ContentStudioView initialDraft={draft} />;
}
