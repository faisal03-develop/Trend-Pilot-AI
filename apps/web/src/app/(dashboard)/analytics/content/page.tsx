import Link from 'next/link';
import { PageHeader } from '@/components/layout/page-header';
import { DataTable, type TableColumn } from '@/components/tables/data-table';
import { FORMAT_LABELS } from '@/lib/constants/design';
import { ROUTES } from '@/lib/constants/routes';
import { formatInteger, formatPercent } from '@/lib/formatters/numbers';
import { TOP_PERFORMING_POSTS } from '@/services/mock-data';
import type { TopPostMetric } from '@trendpilot/contracts';

const COLUMNS: TableColumn<TopPostMetric>[] = [
  {
    key: 'title',
    header: 'Post',
    render: (post) => (
      <Link
        href={ROUTES.publishedPost(post.postId)}
        className="font-body text-body-md font-medium text-light-on-surface dark:text-dark-on-surface hover:underline"
      >
        {post.title}
      </Link>
    ),
  },
  {
    key: 'format',
    header: 'Format',
    render: (post) => (
      <span className="font-label text-label-md text-light-outline dark:text-dark-outline">
        {FORMAT_LABELS[post.format]}
      </span>
    ),
  },
  {
    key: 'impressions',
    header: 'Impressions',
    render: (post) => (
      <span className="font-mono text-mono-sm tabular-nums">{formatInteger(post.impressions)}</span>
    ),
  },
  {
    key: 'reactions',
    header: 'Reactions',
    render: (post) => (
      <span className="font-mono text-mono-sm tabular-nums">{formatInteger(post.reactions)}</span>
    ),
  },
  {
    key: 'comments',
    header: 'Comments',
    render: (post) => (
      <span className="font-mono text-mono-sm tabular-nums">{formatInteger(post.comments)}</span>
    ),
  },
  {
    key: 'engagementRate',
    header: 'Eng. Rate',
    align: 'right',
    render: (post) => (
      <span className="font-mono text-mono-sm text-light-success-text dark:text-dark-success-text tabular-nums">
        {formatPercent(post.engagementRate)}
      </span>
    ),
  },
];

export default function AnalyticsContentPage() {
  return (
    <div className="flex flex-col gap-gutter-lg">
      <PageHeader
        title="Content Analytics Breakdown"
        description="Post-by-post engagement metrics measured from connected social platforms."
      />
      <DataTable columns={COLUMNS} rows={TOP_PERFORMING_POSTS} rowKey={(r) => r.id} />
    </div>
  );
}
