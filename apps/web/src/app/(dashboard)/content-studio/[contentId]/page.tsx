import { notFound } from 'next/navigation';
import { ContentStudioView } from '@/features/content/content-studio-view';
import { getDraftById } from '@/services/content.service';

export default async function ContentStudioDraftPage({
  params,
}: {
  params: Promise<{ contentId: string }>;
}) {
  const { contentId } = await params;
  const draft = await getDraftById(contentId);
  if (!draft) notFound();

  return <ContentStudioView initialDraft={draft} />;
}
