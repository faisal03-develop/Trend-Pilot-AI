import type { ContentFormat } from '@trendpilot/contracts';
import { ContentStudioView } from '@/features/content/content-studio-view';
import { INITIAL_DRAFTS } from '@/services/mock-data';

export default async function ContentStudioPage({
  searchParams,
}: {
  searchParams: Promise<{ trend?: string; format?: string }>;
}) {
  const params = await searchParams;
  const format =
    params.format === 'text' || params.format === 'image' || params.format === 'carousel'
      ? (params.format as ContentFormat)
      : undefined;

  return (
    <ContentStudioView
      initialDraft={INITIAL_DRAFTS[0]}
      initialTrendId={params.trend}
      initialFormat={format}
    />
  );
}
