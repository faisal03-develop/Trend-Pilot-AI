import Link from 'next/link';
import { ExternalLink } from 'lucide-react';
import { Badge } from '@/components/ui/badge';
import { FORMAT_LABELS } from '@/lib/constants/design';
import { ROUTES } from '@/lib/constants/routes';
import { formatInteger, formatPercent } from '@/lib/formatters/numbers';
import type { TopPostMetric } from '@trendpilot/contracts';

export function PublishedPostList({ posts }: { posts: TopPostMetric[] }) {
  return (
    <div className="grid grid-cols-1 md:grid-cols-3 gap-gutter-md">
      {posts.map((post) => (
        <div
          key={post.id}
          className="rounded border border-light-outline-variant bg-light-surface-container-lowest dark:border-dark-outline-variant dark:bg-dark-surface-container-lowest p-5 flex flex-col justify-between gap-4 hover:border-light-secondary dark:hover:border-dark-secondary transition-colors duration-state-change"
        >
          <div className="flex flex-col gap-2">
            <div className="flex items-center justify-between gap-2">
              <Badge variant="success">Published</Badge>
              <span className="font-label text-label-sm text-light-outline dark:text-dark-outline">
                {FORMAT_LABELS[post.format]}
              </span>
            </div>
            <Link
              href={ROUTES.publishedPost(post.postId)}
              className="font-headline text-headline-sm text-light-on-surface dark:text-dark-on-surface hover:underline"
            >
              {post.title}
            </Link>
          </div>

          <div className="pt-3 border-t border-light-outline-variant dark:border-dark-outline-variant flex items-center justify-between gap-2">
            <span className="font-mono text-mono-sm text-light-outline dark:text-dark-outline tabular-nums">
              {formatInteger(post.impressions)} impr.
            </span>
            <div className="flex items-center gap-3">
              {post.postUrl ? (
                <a
                  href={post.postUrl}
                  target="_blank"
                  rel="noreferrer"
                  className="inline-flex items-center gap-1 font-label text-label-sm text-light-secondary dark:text-dark-secondary hover:underline"
                >
                  <ExternalLink className="w-3 h-3" aria-hidden="true" />
                  <span>LinkedIn</span>
                </a>
              ) : null}
              <span className="font-mono text-mono-sm text-light-success-text dark:text-dark-success-text tabular-nums">
                {formatPercent(post.engagementRate)}
              </span>
            </div>
          </div>
        </div>
      ))}
    </div>
  );
}
