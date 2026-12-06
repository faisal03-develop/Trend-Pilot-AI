import { TOP_PERFORMING_POSTS } from './mock-data';
import { env } from '@/config/env';
import { API_ENDPOINTS, apiRequest } from '@/lib/api';

export async function listPublishedPosts() {
  if (env.useMockData) return TOP_PERFORMING_POSTS;
  const items = await apiRequest<Array<{ id: string; content_post_id: string; post_url: string | null; published_at: string }>>(API_ENDPOINTS.publishingPublished);
  return items.map((item) => ({
    ...TOP_PERFORMING_POSTS[0],
    id: item.id,
    postId: item.id,
    publishedAt: item.published_at,
  }));
}

export async function getPublishedPostById(postId: string) {
  if (env.useMockData) return TOP_PERFORMING_POSTS.find((p) => p.postId === postId || p.id === postId);
  const posts = await listPublishedPosts();
  return posts.find((post) => post.postId === postId || post.id === postId);
}
