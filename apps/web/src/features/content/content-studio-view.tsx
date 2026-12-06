'use client';

import { useState } from 'react';
import { useRouter } from 'next/navigation';
import { FileText, Image as ImageIcon, Info, Layers } from 'lucide-react';
import type { CarouselSlide, ContentDraft, ContentFormat } from '@trendpilot/contracts';
import { PageHeader } from '@/components/layout/page-header';
import { Tabs } from '@/components/ui/tabs';
import { StudioConfigPanel, type StudioConfigValues } from '@/components/content';
import { LinkedInDraftEditor } from '@/components/editor';
import { CarouselBuilder, PostVisualGenerator } from '@/components/media';
import { PostPreviewModal } from '@/components/modals/post-preview-modal';
import { ROUTES } from '@/lib/constants/routes';
import { TREND_ITEMS } from '@/services/mock-data';
import { useContentStore } from '@/stores/content.store';

export function ContentStudioView({
  initialDraft,
  initialTrendId,
  initialFormat,
}: {
  initialDraft: ContentDraft;
  initialTrendId?: string;
  initialFormat?: ContentFormat;
}) {
  const router = useRouter();
  const updateDraft = useContentStore((s) => s.updateDraft);
  const submitForApproval = useContentStore((s) => s.submitForApproval);

  const [format, setFormat] = useState<ContentFormat>(initialFormat ?? initialDraft.format);
  const [config, setConfig] = useState<StudioConfigValues>({
    trendId: initialTrendId ?? initialDraft.trendId,
    angle: initialDraft.angle,
    targetAudience: initialDraft.targetAudience,
    tone: initialDraft.tone,
    lengthPreset: initialDraft.lengthPreset,
    language: initialDraft.language,
    ctaPreference: initialDraft.ctaPreference,
    includeHashtags: true,
  });

  const [body, setBody] = useState(initialDraft.body);
  const [imagePrompt, setImagePrompt] = useState(
    initialDraft.imagePrompt ??
      'Minimalist technical architecture diagram of an AI coding agent verification loop, deep indigo on off-white',
  );
  const [slides, setSlides] = useState<CarouselSlide[]>(
    initialDraft.slides ?? [
      { id: 's1', index: 1, title: 'Why Verification Beats Prompting', body: '' },
      { id: 's2', index: 2, title: 'Sandboxed Test Runners', body: '' },
      { id: 's3', index: 3, title: 'Scoped PR Sizing (<150 LOC)', body: '' },
      { id: 's4', index: 4, title: 'Human Approval Gates', body: '' },
    ],
  );
  const [selectedSlideId, setSelectedSlideId] = useState(slides[0]?.id ?? 's1');
  const [previewOpen, setPreviewOpen] = useState(false);
  const [statusMessage, setStatusMessage] = useState<string | null>(null);

  const selectedTrend =
    TREND_ITEMS.find((t) => t.id === config.trendId) ?? TREND_ITEMS[0];

  function handleGenerateContent() {
    const ctaLine =
      config.ctaPreference === 'No CTA (pure insight)'
        ? ''
        : config.ctaPreference === 'Invite benchmark comparisons'
          ? '\n\nWhat benchmarks are you seeing in your production stack?'
          : '\n\nHow are you gating agent-authored changes in your CI pipeline?';

    const hashtagLine = config.includeHashtags
      ? '\n\n#AIAgents #SoftwareEngineering #DevTools'
      : '';

    const generated = `${selectedTrend.summary}\n\nKey takeaway (${config.tone.toLowerCase()} · ${config.targetAudience}):\n${selectedTrend.whyTrending}${ctaLine}${hashtagLine}`;
    setBody(generated);
    setStatusMessage('Generated updated draft from trend intelligence');
  }

  function handleSaveDraft() {
    updateDraft(initialDraft.id, {
      body,
      format,
      trendId: config.trendId,
      trendTitle: selectedTrend.title,
      angle: config.angle,
      targetAudience: config.targetAudience,
      tone: config.tone,
      lengthPreset: config.lengthPreset,
      language: config.language,
      ctaPreference: config.ctaPreference,
      imagePrompt,
      slides,
    });
    setStatusMessage('Draft saved locally');
  }

  function handleSubmitForApproval() {
    submitForApproval(initialDraft.id, {
      title: `${selectedTrend.title} — ${config.angle.split(' (')[0]}`,
      body,
      format,
      trendId: config.trendId,
      trendTitle: selectedTrend.title,
      angle: config.angle,
      targetAudience: config.targetAudience,
      tone: config.tone,
      imagePrompt,
      imageUrl: format === 'image' ? '/images/post_diagram_agentic.jpg' : undefined,
      slides: format === 'carousel' ? slides : undefined,
    });
    router.push(ROUTES.approvals);
  }

  function handleAddHashtag(tag: string) {
    if (!body.includes(tag)) {
      setBody(`${body.trim()}\n${tag}`);
    }
  }

  function handleAddSlide() {
    const nextIndex = slides.length + 1;
    const newSlide: CarouselSlide = {
      id: `s-${Date.now()}`,
      index: nextIndex,
      title: `Key Insight #${nextIndex}`,
      body: '',
    };
    setSlides([...slides, newSlide]);
    setSelectedSlideId(newSlide.id);
  }

  return (
    <div className="flex flex-col gap-gutter-lg">
      <PageHeader
        title="Content Studio"
        description="Turn emerging trends into meaningful content."
        actions={
          <Tabs<ContentFormat>
            ariaLabel="Content formats"
            value={format}
            onChange={setFormat}
            options={[
              { id: 'text', label: 'Text Post', icon: <FileText className="w-3.5 h-3.5" aria-hidden="true" /> },
              { id: 'image', label: 'Image Post', icon: <ImageIcon className="w-3.5 h-3.5" aria-hidden="true" /> },
              { id: 'carousel', label: 'Carousel', icon: <Layers className="w-3.5 h-3.5" aria-hidden="true" /> },
            ]}
          />
        }
      />

      <section className="grid grid-cols-1 xl:grid-cols-12 gap-gutter-lg items-start">
        <StudioConfigPanel
          values={config}
          onChange={(patch) => setConfig((prev) => ({ ...prev, ...patch }))}
          onGenerate={handleGenerateContent}
        />

        <div className="xl:col-span-7 flex flex-col gap-gutter-md">
          <LinkedInDraftEditor
            body={body}
            qualityScore={initialDraft.qualityScore}
            suggestedHashtags={initialDraft.suggestedHashtags}
            statusMessage={statusMessage}
            onBodyChange={setBody}
            onAddHashtag={handleAddHashtag}
            onRegenerate={handleGenerateContent}
            onSaveDraft={handleSaveDraft}
            onPreview={() => setPreviewOpen(true)}
            onSubmitForApproval={handleSubmitForApproval}
          />

          {format === 'text' ? (
            <div
              role="tabpanel"
              className="rounded border border-light-outline-variant bg-light-surface-container-lowest dark:border-dark-outline-variant dark:bg-dark-surface-container-lowest p-4 flex items-center gap-3"
            >
              <Info className="w-4 h-4 text-light-secondary dark:text-dark-secondary shrink-0" aria-hidden="true" />
              <p className="font-body text-body-sm text-light-on-surface-variant dark:text-dark-on-surface-variant">
                Text-only LinkedIn post mode active. Switch tabs above to attach a generated technical visual or multi-slide carousel.
              </p>
            </div>
          ) : null}

          {format === 'image' ? (
            <PostVisualGenerator
              prompt={imagePrompt}
              imageUrl={initialDraft.imageUrl ?? '/images/post_diagram_agentic.jpg'}
              onPromptChange={setImagePrompt}
              onRegenerateImage={() =>
                setStatusMessage('Visual prompt queued for regeneration')
              }
            />
          ) : null}

          {format === 'carousel' ? (
            <CarouselBuilder
              slides={slides}
              selectedSlideId={selectedSlideId}
              onSelectSlide={setSelectedSlideId}
              onAddSlide={handleAddSlide}
              onExportPdf={() =>
                setStatusMessage(`Prepared ${slides.length}-slide PDF export`)
              }
            />
          ) : null}
        </div>
      </section>

      <PostPreviewModal
        open={previewOpen}
        onClose={() => setPreviewOpen(false)}
        content={body}
        format={format}
        imageUrl={initialDraft.imageUrl ?? '/images/post_diagram_agentic.jpg'}
      />
    </div>
  );
}
