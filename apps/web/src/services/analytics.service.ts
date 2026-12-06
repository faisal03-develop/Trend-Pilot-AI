import {
  AI_RECOMMENDATIONS,
  ANALYTICS_KPIS,
  FORMAT_PERFORMANCE,
  TOP_PERFORMING_POSTS,
} from './mock-data';
import { env } from '@/config/env';
import { API_ENDPOINTS, apiRequest } from '@/lib/api';

interface AnalyticsOverviewResponse {
  published_posts: number;
  impressions: number | null;
  reactions: number | null;
  comments: number | null;
  reposts: number | null;
  clicks: number | null;
  engagement_rate: number | null;
  unavailable_metrics: string[];
}

export async function getAnalyticsSummary() {
  if (!env.useMockData) {
    const overview = await apiRequest<AnalyticsOverviewResponse>(API_ENDPOINTS.analyticsOverview);
    return {
      kpis: ANALYTICS_KPIS.map((kpi, index) => {
        const values = [overview.published_posts, overview.impressions, overview.reactions, overview.engagement_rate];
        return index < values.length && values[index] != null
          ? { ...kpi, value: String(values[index]) }
          : kpi;
      }),
      formatPerformance: FORMAT_PERFORMANCE,
      topPosts: await apiRequest<unknown[]>(API_ENDPOINTS.analyticsPosts),
      recommendations: overview.unavailable_metrics.length
        ? [{ id: 'metrics-unavailable', title: 'Limited metrics', description: overview.unavailable_metrics.join(', ') }]
        : AI_RECOMMENDATIONS,
    };
  }
  return {
    kpis: ANALYTICS_KPIS,
    formatPerformance: FORMAT_PERFORMANCE,
    topPosts: TOP_PERFORMING_POSTS,
    recommendations: AI_RECOMMENDATIONS,
  };
}
