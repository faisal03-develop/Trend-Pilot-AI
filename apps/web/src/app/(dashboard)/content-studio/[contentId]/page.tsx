import { ContentStudioDraftView } from '@/features/content';

export default async function ContentStudioDraftPage({
  params,
}: {
  params: Promise<{ contentId: string }>;
}) {
  const { contentId } = await params;
  return <ContentStudioDraftView contentId={contentId} />;
}
