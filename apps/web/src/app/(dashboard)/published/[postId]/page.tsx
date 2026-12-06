import { PublishedPostDetailView } from '@/features/publishing';

export default async function PublishedPostDetailPage({
  params,
}: {
  params: Promise<{ postId: string }>;
}) {
  const { postId } = await params;
  return <PublishedPostDetailView postId={postId} />;
}
