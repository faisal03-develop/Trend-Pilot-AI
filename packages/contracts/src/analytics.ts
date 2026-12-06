import type { ContentFormat } from './common';

export interface AnalyticsKpi {
  id: string;
  label: string;
  value: string;
  delta: string;
  positive: boolean;
  footnote: string;
}

export interface FormatPerformanceMetric {
  format: ContentFormat;
  label: string;
  engagementRate: number;
  widthPercent: number;
}

export interface TopPostMetric {
  id: string;
  postId: string;
  title: string;
  format: ContentFormat;
  impressions: number;
  engagementRate: number;
  reactions: number;
  comments: number;
  publishedLabel: string;
  postUrl?: string | null;
}

export interface AiRecommendation {
  id: string;
  title: string;
  description: string;
}
