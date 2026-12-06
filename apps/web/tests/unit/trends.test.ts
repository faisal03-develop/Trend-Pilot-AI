import { describe, expect, it } from 'vitest';
import { filterTrendsSync } from '@/services/trends.service';
import { TREND_ITEMS } from '@/services/mock-data';
import { formatCharacterCount, formatTrendScore } from '@/lib/formatters/numbers';

describe('Trend filtering & formatters', () => {
  it('filters trends by category and minimum score', () => {
    const result = filterTrendsSync(TREND_ITEMS, {
      category: 'AI & Machine Learning',
      minScore: 85,
    });
    expect(result.length).toBeGreaterThan(0);
    expect(result.every((t) => t.category === 'AI & Machine Learning' && t.score >= 85)).toBe(true);
  });

  it('formats trend scores and character counts consistently', () => {
    expect(formatTrendScore(94)).toBe('94 / 100');
    expect(formatTrendScore(94, false)).toBe('94/100');
    expect(formatCharacterCount(628)).toBe('628 / 3,000 chars');
  });
});
