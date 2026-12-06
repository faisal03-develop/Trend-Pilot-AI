import Link from 'next/link';
import { Badge } from '@/components/ui/badge';
import { FORMAT_LABELS } from '@/lib/constants/design';
import { ROUTES } from '@/lib/constants/routes';
import { formatInteger, formatPercent } from '@/lib/formatters/numbers';
import type { TopPostMetric } from '@trendpilot/contracts';

export function PublishedPostList({ posts }: { posts: TopPostMetric[] }) {
  return (
    <div className="grid grid-cols-1 md:grid-cols-3 gap-gutter-md">
      {posts.map((post) => (
        <Link
          key={post.id}
          href={ROUTES.publishedPost(post.postId)}
          className="rounded border border-light-outline-variant bg-light-surface-container-lowest dark:border-dark-outline-variant dark:bg-dark-surface-container-lowest p-5 flex flex-col justify-between gap-4 hover:border-light-secondary dark:hover:border-dark-secondary transition-colors duration-state-change"
        >
          <div className="flex flex-col gap-2">
            <div className="flex items-center justify-between gap-2">
              <Badge variant="success">Published</Badge>
              <span className="font-label text-label-sm text-light-outline dark:text-dark-outline">
                {FORMAT_LABELS[post.format]}
              </span>
            </div>
            <h2 className="font-headline text-headline-sm text-light-on-surface dark:text-dark-on-surface">
              {post.title}
            </h2>
          </div>

          <div className="pt-3 border-t border-light-outline-variant dark:border-dark-outline-variant flex items-center justify-between">
            <span className="font-mono text-mono-sm text-light-outline dark:text-dark-outline tabular-nums">
              {formatInteger(post.impressions)} impr.
            </span>
            <span className="font-mono text-mono-sm text-light-success-text dark:text-dark-success-text tabular-nums">
              {formatPercent(post.engagementRate)}
            </span>
          </div>
        </Link>
      ))}
    </div>
  );
}
