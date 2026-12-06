import { env } from '@/config/env';
import { API_ENDPOINTS, apiRequest } from '@/lib/api';
import type { TrendItem } from '@trendpilot/contracts';
import { TREND_ITEMS } from './mock-data';

export interface TrendFilterParams {
  query?: string;
  category?: string;
  lifecycle?: string;
  minScore?: number;
  source?: string;
}

export async function listTrends(filters?: TrendFilterParams): Promise<TrendItem[]> {
  if (!env.useMockData) {
    const page = await apiRequest<{ items: Array<Record<string, unknown>> }>(API_ENDPOINTS.trends);
    return page.items.map((item) => {
      const scoreBreakdown = (item.score_breakdown as Record<string, number> | undefined) ?? {};
      const score = Number(item.score ?? 0);
      return {
        id: String(item.id),
        slug: String(item.slug),
        title: String(item.title),
        category: 'Technology News',
        score,
        lifecycle: String(item.lifecycle ?? 'emerging') as TrendItem['lifecycle'],
        momentumDelta: `${Number(item.momentum ?? 0) >= 0 ? '+' : ''}${Number(item.momentum ?? 0).toFixed(1)}%`,
        sourceCount: Number(item.source_count ?? 0),
        detectedLabel: String(item.first_seen_at ?? ''),
        updatedLabel: String(item.last_seen_at ?? ''),
        summary: String(item.summary ?? ''),
        whyTrending: String(scoreBreakdown.explanation ?? ''),
        breakdown: {
          velocity: Number(scoreBreakdown.momentum ?? item.momentum ?? 0),
          diversity: Number(scoreBreakdown.relevance ?? item.relevance ?? 0),
          engagement: Number(scoreBreakdown.engagement ?? item.engagement ?? 0),
        },
        sparkline: [],
        trajectory: [],
        relatedTopics: (item.keywords as string[] | undefined) ?? [],
        opportunities: [],
        sources: [],
      };
    });
  }
  return filterTrendsSync(TREND_ITEMS, filters);
}

export async function getTrendById(trendId: string): Promise<TrendItem | undefined> {
  if (!env.useMockData) {
    const item = await apiRequest<Record<string, unknown>>(API_ENDPOINTS.trendById(trendId));
    const scoreBreakdown = (item.score_breakdown as Record<string, number> | undefined) ?? {};
    return {
      id: String(item.id),
      slug: String(item.slug),
      title: String(item.title),
      category: 'Technology News',
      score: Number(item.score ?? 0),
      lifecycle: String(item.lifecycle ?? 'emerging') as TrendItem['lifecycle'],
      momentumDelta: `${Number(item.momentum ?? 0) >= 0 ? '+' : ''}${Number(item.momentum ?? 0).toFixed(1)}%`,
      sourceCount: Number(item.source_count ?? 0),
      detectedLabel: String(item.first_seen_at ?? ''),
      updatedLabel: String(item.last_seen_at ?? ''),
      summary: String(item.summary ?? ''),
      whyTrending: String(scoreBreakdown.explanation ?? ''),
      breakdown: {
        velocity: Number(scoreBreakdown.momentum ?? item.momentum ?? 0),
        diversity: Number(scoreBreakdown.relevance ?? item.relevance ?? 0),
        engagement: Number(scoreBreakdown.engagement ?? item.engagement ?? 0),
      },
      sparkline: [],
      trajectory: [],
      relatedTopics: (item.keywords as string[] | undefined) ?? [],
      opportunities: [],
      sources: [],
    };
  }
  return TREND_ITEMS.find((item) => item.id === trendId || item.slug === trendId);
}

export function filterTrendsSync(
  items: TrendItem[],
  filters?: TrendFilterParams,
): TrendItem[] {
  if (!filters) return items;
  return items.filter((item) => {
    if (filters.query) {
      const q = filters.query.toLowerCase();
      const match =
        item.title.toLowerCase().includes(q) ||
        item.summary.toLowerCase().includes(q) ||
        item.category.toLowerCase().includes(q);
      if (!match) return false;
    }
    if (filters.category && filters.category !== 'All Categories') {
      if (item.category !== filters.category) return false;
    }
    if (filters.lifecycle && filters.lifecycle !== 'Lifecycle: All') {
      if (item.lifecycle !== filters.lifecycle.toLowerCase()) return false;
    }
    if (filters.minScore && item.score < filters.minScore) {
      return false;
    }
    if (filters.source && filters.source !== 'Source: All') {
      const hasSource = item.sources.some((s) => s.platform === filters.source);
      if (!hasSource) return false;
    }
    return true;
  });
}
