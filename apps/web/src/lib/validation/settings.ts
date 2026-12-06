import { z } from 'zod';

export const aiPreferencesSchema = z.object({
  defaultTone: z.enum(['Analytical', 'Professional', 'Conversational', 'Educational', 'Opinionated']),
  defaultLength: z.enum(['Short (80–140 words)', 'Medium (150–250 words)', 'Deep Dive (300+ words)']),
  maxHashtags: z.number().min(0).max(5),
  requireFactualVerification: z.boolean(),
  autoPublishEnabled: z.literal(false),
});
