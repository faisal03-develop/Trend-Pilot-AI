import type { ContentFormat, DraftStatus, ISODateString, PlatformType } from './common';

export interface CarouselSlide {
  id: string;
  index: number;
  title: string;
  body: string;
}

export interface ContentIdea {
  id: string;
  trendId: string;
  trendTitle: string;
  format: ContentFormat;
  title: string;
  rationale: string;
  score: number;
}

export interface ContentDraft {
  id: string;
  title: string;
  trendId: string;
  trendTitle: string;
  platform: PlatformType;
  format: ContentFormat;
  status: DraftStatus;
  qualityScore: number;
  body: string;
  hashtags: string[];
  suggestedHashtags: string[];
  angle: string;
  targetAudience: string;
  tone: string;
  lengthPreset: string;
  language: string;
  ctaPreference: string;
  imagePrompt?: string;
  imageUrl?: string;
  slides?: CarouselSlide[];
  factualWarning?: string;
  supportingSources: { label: string; href: string }[];
  versionNote: string;
  scheduledAt?: ISODateString;
  scheduledLabel?: string;
  publishedAt?: ISODateString;
  createdLabel: string;
}
