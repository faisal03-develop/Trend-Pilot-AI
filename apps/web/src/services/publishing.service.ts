import type { ContentFormat, TopPostMetric } from '@trendpilot/contracts';
import { TOP_PERFORMING_POSTS } from './mock-data';
import { env } from '@/config/env';
import { API_ENDPOINTS, apiRequest } from '@/lib/api';

export interface PublishedPostApi {
  id: string;
  content_post_id: string;
  social_account_id: string;
  external_post_id: string;
  post_url: string | null;
  published_at: string;
  status: string;
  content_title?: string | null;
  platform?: string | null;
  format?: string | null;
}

export interface PublishNowResponse {
  job_id: string;
  status: string;
  message: string;
  published_post?: PublishedPostApi | null;
}

export interface PublishNowInput {
  contentId: string;
  socialAccountId: string;
  idempotencyKey?: string;
}

function toContentFormat(value: string | null | undefined): ContentFormat {
  return value === 'carousel' || value === 'image' ? value : 'text';
}

function formatPublishedLabel(value: string): string {
  const date = new Date(value);
  if (Number.isNaN(date.getTime())) return value;
  return new Intl.DateTimeFormat('en-US', {
    month: 'short',
    day: 'numeric',
    hour: '2-digit',
    minute: '2-digit',
  }).format(date);
}

export async function listPublishedPosts(): Promise<TopPostMetric[]> {
  if (env.useMockData) return TOP_PERFORMING_POSTS;
  const items = await apiRequest<PublishedPostApi[]>(API_ENDPOINTS.publishingPublished);
  return items.map((item) => ({
    id: item.id,
    postId: item.id,
    title: item.content_title ?? 'Published post',
    format: toContentFormat(item.format),
    impressions: 0,
    engagementRate: 0,
    reactions: 0,
    comments: 0,
    publishedLabel: formatPublishedLabel(item.published_at),
    postUrl: item.post_url,
  }));
}

export async function getPublishedPostById(postId: string) {
  if (env.useMockData) return TOP_PERFORMING_POSTS.find((p) => p.postId === postId || p.id === postId);
  const posts = await listPublishedPosts();
  return posts.find((post) => post.postId === postId || post.id === postId);
}

export async function publishNow(input: PublishNowInput): Promise<PublishNowResponse> {
  return apiRequest<PublishNowResponse>(`${API_ENDPOINTS.publishingPublish}?sync=true`, {
    method: 'POST',
    body: JSON.stringify({
      content_id: input.contentId,
      social_account_id: input.socialAccountId,
      confirm: true,
      idempotency_key: input.idempotencyKey ?? null,
    }),
  });
}
