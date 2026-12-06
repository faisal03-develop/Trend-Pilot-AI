import { describe, expect, it } from 'vitest';
import type { ContentDraft, TrendItem } from '../src';

describe('@trendpilot/contracts', () => {
  it('exposes TrendItem and ContentDraft contracts cleanly', () => {
    const sampleTrend: Partial<TrendItem> = {
      id: 'ai-coding-agents',
      score: 94,
      lifecycle: 'growing',
    };
    const sampleDraft: Partial<ContentDraft> = {
      id: 'draft-1',
      format: 'image',
      status: 'awaiting_approval',
    };
    expect(sampleTrend.score).toBe(94);
    expect(sampleDraft.status).toBe('awaiting_approval');
  });
});
