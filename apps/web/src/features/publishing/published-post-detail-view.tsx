'use client';

import { useEffect, useState } from 'react';
import Link from 'next/link';
import { ArrowLeft, ExternalLink } from 'lucide-react';
import type { TopPostMetric } from '@trendpilot/contracts';
import { PageHeader } from '@/components/layout/page-header';
import { Badge } from '@/components/ui/badge';
import { StatusBanner } from '@/components/feedback/status-banner';
import { EmptyState } from '@/components/feedback/empty-state';
import { FORMAT_LABELS } from '@/lib/constants/design';
import { ROUTES } from '@/lib/constants/routes';
import { formatInteger, formatPercent } from '@/lib/formatters/numbers';
import { getPublishedPostById } from '@/services/publishing.service';

export function PublishedPostDetailView({ postId }: { postId: string }) {
  const [post, setPost] = useState<TopPostMetric | null>(null);
  const [loading, setLoading] = useState(true);
  const [error, setError] = useState<string | null>(null);

  useEffect(() => {
    let active = true;
    getPublishedPostById(postId)
      .then((item) => {
        if (active) setPost(item ?? null);
      })
      .catch((loadError: unknown) => {
        if (active) {
          setError(loadError instanceof Error ? loadError.message : 'Unable to load this published post');
        }
      })
      .finally(() => {
        if (active) setLoading(false);
      });
    return () => {
      active = false;
    };
  }, [postId]);

  if (loading) {
    return (
      <p className="font-body text-body-sm text-light-outline dark:text-dark-outline">
        Loading published post…
      </p>
    );
  }

  if (error) {
    return <StatusBanner tone="warning" title="Published post unavailable" message={error} />;
  }

  if (!post) {
    return (
      <EmptyState
        title="Published post not found"
        description="This post may have been removed or was never published in this workspace."
        action={
          <Link
            href={ROUTES.published}
            className="font-label text-label-lg text-light-secondary dark:text-dark-secondary hover:underline"
          >
            Back to Published Posts
          </Link>
        }
      />
    );
  }

  return (
    <div className="flex flex-col gap-gutter-lg">
      <PageHeader
        title={post.title}
        description={`LinkedIn ${FORMAT_LABELS[post.format]} · Published ${post.publishedLabel}`}
        actions={
          <div className="flex flex-wrap items-center gap-2">
            {post.postUrl ? (
              <a
                href={post.postUrl}
                target="_blank"
                rel="noreferrer"
                className="inline-flex items-center gap-1.5 px-3 py-2 rounded-sm bg-light-primary text-light-on-primary dark:bg-dark-primary dark:text-dark-on-primary font-label text-label-lg"
              >
                <ExternalLink className="w-4 h-4" aria-hidden="true" />
                <span>View on LinkedIn</span>
              </a>
            ) : null}
            <Link
              href={ROUTES.published}
              className="inline-flex items-center gap-1.5 px-3 py-2 rounded-sm border border-light-outline-variant bg-light-surface-container-lowest dark:border-dark-outline-variant dark:bg-dark-surface-container-lowest font-label text-label-lg text-light-on-surface dark:text-dark-on-surface"
            >
              <ArrowLeft className="w-4 h-4" aria-hidden="true" />
              <span>All Published Posts</span>
            </Link>
          </div>
        }
      />

      <div className="grid grid-cols-1 sm:grid-cols-3 gap-gutter-md">
        <div className="rounded border border-light-outline-variant bg-light-surface-container-lowest dark:border-dark-outline-variant dark:bg-dark-surface-container-lowest p-5 flex flex-col gap-1">
          <span className="font-label text-label-md text-light-outline dark:text-dark-outline">
            Impressions
          </span>
          <span className="font-headline text-headline-lg tabular-nums">
            {formatInteger(post.impressions)}
          </span>
        </div>
        <div className="rounded border border-light-outline-variant bg-light-surface-container-lowest dark:border-dark-outline-variant dark:bg-dark-surface-container-lowest p-5 flex flex-col gap-1">
          <span className="font-label text-label-md text-light-outline dark:text-dark-outline">
            Engagement Rate
          </span>
          <span className="font-headline text-headline-lg text-light-success-text dark:text-dark-success-text tabular-nums">
            {formatPercent(post.engagementRate)}
          </span>
        </div>
        <div className="rounded border border-light-outline-variant bg-light-surface-container-lowest dark:border-dark-outline-variant dark:bg-dark-surface-container-lowest p-5 flex flex-col gap-1">
          <span className="font-label text-label-md text-light-outline dark:text-dark-outline">
            Reactions &amp; Comments
          </span>
          <div className="flex items-center gap-2">
            <span className="font-headline text-headline-lg tabular-nums">
              {formatInteger(post.reactions)} / {formatInteger(post.comments)}
            </span>
            <Badge variant="success">Verified</Badge>
          </div>
        </div>
      </div>
    </div>
  );
}
