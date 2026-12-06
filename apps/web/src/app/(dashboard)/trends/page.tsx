import { ExploreTrendsView } from '@/features/trends/explore-trends-view';
import { listTrends } from '@/services/trends.service';

export default async function TrendsPage() {
  const trends = await listTrends();
  return <ExploreTrendsView initialTrends={trends} />;
}
