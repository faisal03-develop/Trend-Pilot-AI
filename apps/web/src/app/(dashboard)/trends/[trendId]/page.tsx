import { TrendDetailView } from '@/features/trends';

export default async function TrendDetailPage({
  params,
}: {
  params: Promise<{ trendId: string }>;
}) {
  const { trendId } = await params;
  return <TrendDetailView trendId={trendId} />;
}
