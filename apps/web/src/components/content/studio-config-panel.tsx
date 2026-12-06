'use client';

import { Sparkles } from 'lucide-react';
import { Button } from '@/components/ui/button';
import { Select } from '@/components/ui/input';
import { FormField } from '@/components/forms/form-field';
import { TREND_ITEMS } from '@/services/mock-data';

export interface StudioConfigValues {
  trendId: string;
  angle: string;
  targetAudience: string;
  tone: string;
  lengthPreset: string;
  language: string;
  ctaPreference: string;
  includeHashtags: boolean;
}

export function StudioConfigPanel({
  values,
  onChange,
  onGenerate,
}: {
  values: StudioConfigValues;
  onChange: (patch: Partial<StudioConfigValues>) => void;
  onGenerate: () => void;
}) {
  return (
    <div className="xl:col-span-5 rounded border border-light-outline-variant bg-light-surface-container-lowest dark:border-dark-outline-variant dark:bg-dark-surface-container-lowest p-5 flex flex-col gap-5">
      {/* 1. Topic Selection */}
      <div className="flex flex-col gap-3">
        <div className="flex items-center justify-between">
          <h2 className="font-headline text-headline-sm text-light-on-surface dark:text-dark-on-surface">
            1. Topic &amp; Angle
          </h2>
          <span className="font-label text-label-sm text-light-secondary dark:text-dark-secondary">
            From Explore Trends
          </span>
        </div>

        <FormField id="trend-select" label="Selected Trend or Custom Topic">
          <Select
            id="trend-select"
            value={values.trendId}
            onChange={(e) => onChange({ trendId: e.target.value })}
            className="w-full font-body text-body-sm bg-light-surface dark:bg-dark-surface"
          >
            {TREND_ITEMS.map((trend) => (
              <option key={trend.id} value={trend.id}>
                {trend.title} (Score {trend.score} · {trend.momentumDelta})
              </option>
            ))}
            <option value="custom">Custom topic...</option>
          </Select>
        </FormField>

        <FormField id="angle-select" label="Content Angle">
          <Select
            id="angle-select"
            value={values.angle}
            onChange={(e) => onChange({ angle: e.target.value })}
            className="w-full font-body text-body-sm bg-light-surface dark:bg-dark-surface"
          >
            <option>Practical Architecture Lesson (Recommended)</option>
            <option>Contrarian Engineering Take</option>
            <option>Benchmark &amp; Tradeoff Breakdown</option>
          </Select>
        </FormField>
      </div>

      {/* 2. Configuration */}
      <div className="pt-4 border-t border-light-outline-variant dark:border-dark-outline-variant flex flex-col gap-3">
        <h2 className="font-headline text-headline-sm text-light-on-surface dark:text-dark-on-surface">
          2. Configuration
        </h2>

        <div className="grid grid-cols-1 sm:grid-cols-2 gap-3">
          <FormField id="audience-select" label="Target Audience">
            <Select
              id="audience-select"
              value={values.targetAudience}
              onChange={(e) => onChange({ targetAudience: e.target.value })}
              className="w-full font-body text-body-sm bg-light-surface dark:bg-dark-surface"
            >
              <option>Staff &amp; Senior Engineers</option>
              <option>AI Founders &amp; CTOs</option>
              <option>Product Engineers</option>
            </Select>
          </FormField>

          <FormField id="tone-select" label="Writing Tone">
            <Select
              id="tone-select"
              value={values.tone}
              onChange={(e) => onChange({ tone: e.target.value })}
              className="w-full font-body text-body-sm bg-light-surface dark:bg-dark-surface"
            >
              <option>Analytical</option>
              <option>Professional</option>
              <option>Conversational</option>
              <option>Educational</option>
              <option>Opinionated</option>
            </Select>
          </FormField>

          <FormField id="length-select" label="Length">
            <Select
              id="length-select"
              value={values.lengthPreset}
              onChange={(e) => onChange({ lengthPreset: e.target.value })}
              className="w-full font-body text-body-sm bg-light-surface dark:bg-dark-surface"
            >
              <option>Medium (150–250 words)</option>
              <option>Short (80–140 words)</option>
              <option>Deep Dive (300+ words)</option>
            </Select>
          </FormField>

          <FormField id="language-select" label="Language">
            <Select
              id="language-select"
              value={values.language}
              onChange={(e) => onChange({ language: e.target.value })}
              className="w-full font-body text-body-sm bg-light-surface dark:bg-dark-surface"
            >
              <option>English (US)</option>
              <option>English (UK)</option>
            </Select>
          </FormField>
        </div>

        <FormField id="cta-select" label="Call-to-Action Preference">
          <Select
            id="cta-select"
            value={values.ctaPreference}
            onChange={(e) => onChange({ ctaPreference: e.target.value })}
            className="w-full font-body text-body-sm bg-light-surface dark:bg-dark-surface"
          >
            <option>Ask an open engineering question</option>
            <option>Invite benchmark comparisons</option>
            <option>No CTA (pure insight)</option>
          </Select>
        </FormField>

        <label className="flex items-center justify-between pt-1 cursor-pointer">
          <span className="font-body text-body-sm text-light-on-surface dark:text-dark-on-surface">
            Generate relevant hashtags (max 3)
          </span>
          <input
            type="checkbox"
            checked={values.includeHashtags}
            onChange={(e) => onChange({ includeHashtags: e.target.checked })}
            className="rounded-xs border-light-outline-variant text-light-secondary focus:ring-light-secondary dark:border-dark-outline-variant"
          />
        </label>
      </div>

      <Button variant="primary" className="w-full py-2.5" onClick={onGenerate}>
        <Sparkles className="w-4 h-4" aria-hidden="true" />
        <span>Generate Content</span>
      </Button>
    </div>
  );
}
