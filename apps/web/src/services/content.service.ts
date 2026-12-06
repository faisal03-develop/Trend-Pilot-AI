import type { ContentDraft, ContentFormat, ContentIdea } from '@trendpilot/contracts';
import { INITIAL_DRAFTS, RECOMMENDED_IDEAS } from './mock-data';
import { env } from '@/config/env';
import { API_ENDPOINTS, apiRequest } from '@/lib/api';

interface BackendContent {
  id: string;
  title: string;
  trend_id: string | null;
  format: string;
  status: string;
  body: string | null;
  hook: string | null;
  conclusion: string | null;
  call_to_action: string | null;
  hashtags: string[];
  content_angle: string | null;
  suggested_audience: string | null;
  writing_style: string;
  quality_score: number;
  sources: Array<{ title?: string; url?: string }>;
  scheduled_at: string | null;
  published_at: string | null;
  created_at: string;
}

interface PageResponse<T> {
  items: T[];
  total: number;
  page: number;
  page_size: number;
  pages: number;
}

function toDraft(item: BackendContent): ContentDraft {
  const statusMap: Record<string, ContentDraft['status']> = {
    draft: 'draft',
    awaiting_review: 'awaiting_approval',
    pending_approval: 'awaiting_approval',
    approved: 'approved',
    scheduled: 'scheduled',
    published: 'published',
    rejected: 'rejected',
  };
  return {
    id: item.id,
    title: item.title,
    trendId: item.trend_id ?? '',
    trendTitle: '',
    platform: 'linkedin',
    format: item.format === 'carousel' ? 'carousel' : item.format === 'image' ? 'image' : 'text',
    status: statusMap[item.status] ?? 'draft',
    qualityScore: Math.round(item.quality_score * 100),
    body: [item.hook, item.body, item.conclusion, item.call_to_action].filter(Boolean).join('\n\n'),
    hashtags: item.hashtags ?? [],
    suggestedHashtags: item.hashtags ?? [],
    angle: item.content_angle ?? '',
    targetAudience: item.suggested_audience ?? '',
    tone: item.writing_style,
    lengthPreset: 'standard',
    language: 'English',
    ctaPreference: item.call_to_action ?? '',
    scheduledAt: item.scheduled_at ?? undefined,
    publishedAt: item.published_at ?? undefined,
    supportingSources: item.sources.map((source, index) => ({
      label: source.title ?? `Source ${index + 1}`,
      href: source.url ?? '#',
    })),
    versionNote: '',
    createdLabel: item.created_at,
  };
}

export async function listContentDrafts(): Promise<ContentDraft[]> {
  if (env.useMockData) return INITIAL_DRAFTS;
  const page = await apiRequest<PageResponse<BackendContent>>(API_ENDPOINTS.contentDrafts);
  return page.items.map(toDraft);
}

export async function getDraftById(contentId: string): Promise<ContentDraft | undefined> {
  if (env.useMockData) return INITIAL_DRAFTS.find((d) => d.id === contentId);
  return toDraft(await apiRequest<BackendContent>(API_ENDPOINTS.contentById(contentId)));
}

export interface ContentDraftInput {
  title: string;
  body: string;
  format: ContentFormat;
  contentAngle?: string;
  suggestedAudience?: string;
  writingStyle?: string;
}

export async function createDraft(input: ContentDraftInput): Promise<ContentDraft> {
  const item = await apiRequest<BackendContent>(API_ENDPOINTS.contentDrafts, {
    method: 'POST',
    body: JSON.stringify({
      title: input.title,
      body: input.body,
      format: input.format,
      content_angle: input.contentAngle ?? null,
      suggested_audience: input.suggestedAudience ?? null,
      writing_style: input.writingStyle ?? 'professional',
    }),
  });
  return toDraft(item);
}

export interface ContentDraftUpdate {
  title: string;
  body: string;
  contentAngle?: string;
  suggestedAudience?: string;
  changeSummary?: string;
}

export async function updateDraft(
  contentId: string,
  input: ContentDraftUpdate,
): Promise<ContentDraft> {
  // The editor renders a single body. Clear the structured fields so the
  // publish composer does not duplicate text that is already in `body`.
  const item = await apiRequest<BackendContent>(API_ENDPOINTS.contentById(contentId), {
    method: 'PATCH',
    body: JSON.stringify({
      title: input.title,
      body: input.body,
      hook: null,
      conclusion: null,
      call_to_action: null,
      hashtags: [],
      content_angle: input.contentAngle ?? null,
      suggested_audience: input.suggestedAudience ?? null,
      change_summary: input.changeSummary ?? 'Edited in Content Studio',
    }),
  });
  return toDraft(item);
}

export async function submitDraftForReview(contentId: string): Promise<ContentDraft> {
  const item = await apiRequest<BackendContent>(API_ENDPOINTS.contentSubmitReview(contentId), {
    method: 'POST',
    body: JSON.stringify({}),
  });
  return toDraft(item);
}

export async function listRecommendedIdeas(): Promise<ContentIdea[]> {
  if (env.useMockData) return RECOMMENDED_IDEAS;
  const page = await apiRequest<PageResponse<{ id: string; trend_id: string | null; title: string; angle: string | null; rationale: string | null; format_suggestion: string | null; score: number }>>(API_ENDPOINTS.contentIdeas);
  return page.items.map((idea) => ({
    id: idea.id,
    trendId: idea.trend_id ?? '',
    trendTitle: '',
    format: idea.format_suggestion === 'carousel' ? 'carousel' : idea.format_suggestion === 'image' ? 'image' : 'text',
    title: idea.title,
    rationale: idea.rationale ?? '',
    score: Math.round(idea.score),
  }));
}
