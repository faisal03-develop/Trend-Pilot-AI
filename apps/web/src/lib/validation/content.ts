import { z } from 'zod';

export const contentDraftSchema = z.object({
  title: z.string().min(3, 'Title must be at least 3 characters').max(140),
  trendId: z.string().min(1),
  format: z.enum(['text', 'image', 'carousel']),
  body: z.string().min(10, 'Post body must be at least 10 characters').max(3000),
  targetAudience: z.string().min(1),
  tone: z.string().min(1),
  lengthPreset: z.string().min(1),
  language: z.string().min(1),
  ctaPreference: z.string().min(1),
  includeHashtags: z.boolean(),
});

export type ContentDraftFormValues = z.infer<typeof contentDraftSchema>;
