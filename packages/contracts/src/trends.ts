import type { ISODateString, LifecycleStage } from './common';

export interface TrendSourceReference {
  id: string;
  platform: 'Hacker News' | 'Reddit' | 'Google Trends' | 'YouTube' | 'GitHub';
  title: string;
  url: string;
  credibility: 'High' | 'Verified' | 'Emerging';
  publishedAt: ISODateString;
}

export interface TrendScoreBreakdown {
  velocity: number;
  diversity: number;
  engagement: number;
}

export interface TrendItem {
  id: string;
  slug: string;
  title: string;
  category:
    | 'AI & Machine Learning'
    | 'Software Engineering'
    | 'Web Development'
    | 'Technology News';
  score: number;
  lifecycle: LifecycleStage;
  momentumDelta: string;
  sourceCount: number;
  detectedLabel: string;
  updatedLabel: string;
  summary: string;
  whyTrending: string;
  breakdown: TrendScoreBreakdown;
  sparkline: number[];
  trajectory: number[];
  relatedTopics: string[];
  opportunities: string[];
  sources: TrendSourceReference[];
}
