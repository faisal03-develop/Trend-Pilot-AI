'use client';

import { useState } from 'react';
import { SettingsShell } from '@/components/settings/settings-shell';
import { FormField } from '@/components/forms/form-field';
import { Select } from '@/components/ui/input';
import { Button } from '@/components/ui/button';
import { StatusBanner } from '@/components/feedback/status-banner';

export default function AiPreferencesPage() {
  const [tone, setTone] = useState('Analytical');
  const [length, setLength] = useState('Medium (150–250 words)');
  const [saved, setSaved] = useState(false);

  return (
    <SettingsShell
      title="AI Preferences"
      description="Tune default generation tone, factual verification checks, and model guardrails."
    >
      <div className="max-w-2xl flex flex-col gap-4">
        <StatusBanner
          tone="neutral"
          message="Auto-publishing remains permanently disabled at the workspace level."
        />
        <div className="rounded border border-light-outline-variant bg-light-surface-container-lowest dark:border-dark-outline-variant dark:bg-dark-surface-container-lowest p-6 flex flex-col gap-4">
          <FormField id="ai-tone" label="Default Writing Tone">
            <Select id="ai-tone" value={tone} onChange={(e) => setTone(e.target.value)} className="w-full">
              <option>Analytical</option>
              <option>Professional</option>
              <option>Conversational</option>
              <option>Educational</option>
              <option>Opinionated</option>
            </Select>
          </FormField>
          <FormField id="ai-length" label="Default Post Length">
            <Select id="ai-length" value={length} onChange={(e) => setLength(e.target.value)} className="w-full">
              <option>Short (80–140 words)</option>
              <option>Medium (150–250 words)</option>
              <option>Deep Dive (300+ words)</option>
            </Select>
          </FormField>
          <div className="flex items-center justify-between pt-2">
            <span className="font-label text-label-sm text-light-success-text dark:text-dark-success-text">
              {saved ? 'AI preferences updated' : ''}
            </span>
            <Button onClick={() => setSaved(true)}>Save Preferences</Button>
          </div>
        </div>
      </div>
    </SettingsShell>
  );
}
