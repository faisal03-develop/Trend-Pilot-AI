'use client';

import { useEffect, useState } from 'react';
import Link from 'next/link';
import type { TopPostMetric } from '@trendpilot/contracts';
import { PageHeader } from '@/components/layout/page-header';
import { StatusBanner } from '@/components/feedback/status-banner';
import { PublishedPostList } from '@/components/publishing/published-post-list';
import { ROUTES } from '@/lib/constants/routes';
import { listPublishedPosts } from '@/services/publishing.service';

export function PublishedPostsView() {
  const [posts, setPosts] = useState<TopPostMetric[] | null>(null);
  const [error, setError] = useState<string | null>(null);

  useEffect(() => {
    let active = true;
    listPublishedPosts()
      .then((items) => {
        if (active) setPosts(items);
      })
      .catch((loadError: unknown) => {
        if (active) {
          setError(loadError instanceof Error ? loadError.message : 'Unable to load published posts');
        }
      });
    return () => {
      active = false;
    };
  }, []);

  return (
    <div className="flex flex-col gap-gutter-lg">
      <PageHeader
        title="Published Posts"
        description="Measured performance and audit history for approved LinkedIn posts."
        actions={
          <Link
            href={ROUTES.analytics}
            className="px-4 py-2 rounded-sm border border-light-outline-variant bg-light-surface-container-lowest dark:border-dark-outline-variant dark:bg-dark-surface-container-lowest font-label text-label-lg text-light-on-surface dark:text-dark-on-surface hover:bg-light-surface-container-low dark:hover:bg-dark-surface-container-low"
          >
            Open Analytics
          </Link>
        }
      />

      {error ? (
        <StatusBanner tone="warning" title="Published posts unavailable" message={error} />
      ) : null}

      {!error && posts === null ? (
        <p className="font-body text-body-sm text-light-outline dark:text-dark-outline">
          Loading published posts…
        </p>
      ) : null}

      {posts ? <PublishedPostList posts={posts} /> : null}
    </div>
  );
}
