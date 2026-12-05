import Link from 'next/link';
import { PageHeader } from '@/components/layout/page-header';
import { PublishedPostList } from '@/components/publishing/published-post-list';
import { ROUTES } from '@/lib/constants/routes';
import { listPublishedPosts } from '@/services/publishing.service';

export default async function PublishedPage() {
  const posts = await listPublishedPosts();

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
      <PublishedPostList posts={posts} />
    </div>
  );
}
