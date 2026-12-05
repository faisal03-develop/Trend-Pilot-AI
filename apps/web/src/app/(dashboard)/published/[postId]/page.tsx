import Link from 'next/link';
import { notFound } from 'next/navigation';
import { ArrowLeft } from 'lucide-react';
import { PageHeader } from '@/components/layout/page-header';
import { Badge } from '@/components/ui/badge';
import { FORMAT_LABELS } from '@/lib/constants/design';
import { ROUTES } from '@/lib/constants/routes';
import { formatInteger, formatPercent } from '@/lib/formatters/numbers';
import { getPublishedPostById } from '@/services/publishing.service';

export default async function PublishedPostDetailPage({
  params,
}: {
  params: Promise<{ postId: string }>;
}) {
  const { postId } = await params;
  const post = await getPublishedPostById(postId);
  if (!post) notFound();

  return (
    <div className="flex flex-col gap-gutter-lg">
      <PageHeader
        title={post.title}
        description={`LinkedIn ${FORMAT_LABELS[post.format]} · Published ${post.publishedLabel}`}
        actions={
          <Link
            href={ROUTES.published}
            className="inline-flex items-center gap-1.5 px-3 py-2 rounded-sm border border-light-outline-variant bg-light-surface-container-lowest dark:border-dark-outline-variant dark:bg-dark-surface-container-lowest font-label text-label-lg text-light-on-surface dark:text-dark-on-surface"
          >
            <ArrowLeft className="w-4 h-4" aria-hidden="true" />
            <span>All Published Posts</span>
          </Link>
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
