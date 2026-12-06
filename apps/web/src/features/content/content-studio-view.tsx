'use client';

import { useState } from 'react';
import { useRouter } from 'next/navigation';
import { FileText, Image as ImageIcon, Info, Layers } from 'lucide-react';
import type { CarouselSlide, ContentDraft, ContentFormat } from '@trendpilot/contracts';
import { StatusBanner } from '@/components/feedback/status-banner';
import { PageHeader } from '@/components/layout/page-header';
import { Tabs } from '@/components/ui/tabs';
import { StudioConfigPanel, type StudioConfigValues } from '@/components/content';
import { LinkedInDraftEditor } from '@/components/editor';
import { CarouselBuilder, PostVisualGenerator } from '@/components/media';
import { PostPreviewModal } from '@/components/modals/post-preview-modal';
import { PublishNowModal } from '@/components/modals/publish-now-modal';
import { toWritingStyle, usePublishNow } from '@/features/publishing/use-publish-now';
import { ROUTES } from '@/lib/constants/routes';
import { createDraft, updateDraft } from '@/services/content.service';
import { TREND_ITEMS } from '@/services/mock-data';
import { useContentStore } from '@/stores/content.store';

const UUID_PATTERN =
  /^[0-9a-f]{8}-[0-9a-f]{4}-[0-9a-f]{4}-[0-9a-f]{4}-[0-9a-f]{12}$/i;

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
  const publisher = usePublishNow();
  const updateLocalDraft = useContentStore((s) => s.updateDraft);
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
  const [title, setTitle] = useState(initialDraft.title);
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
  const [publishOpen, setPublishOpen] = useState(false);
  const [statusMessage, setStatusMessage] = useState<string | null>(null);
  const [contentId, setContentId] = useState<string | null>(() =>
    UUID_PATTERN.test(initialDraft.id) ? initialDraft.id : null,
  );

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
    setTitle(`${selectedTrend.title} — ${config.angle.split(' (')[0]}`);
    setStatusMessage('Generated updated draft from trend intelligence');
  }

  async function handleSaveDraft() {
    try {
      let savedId = contentId;
      if (savedId) {
        await updateDraft(savedId, {
          title: draftTitle,
          body,
          contentAngle: config.angle,
          suggestedAudience: config.targetAudience,
          changeSummary: 'Saved in Content Studio',
        });
      } else {
        const created = await createDraft({
          title: draftTitle,
          body,
          format,
          contentAngle: config.angle,
          suggestedAudience: config.targetAudience,
          writingStyle: toWritingStyle(config.tone),
        });
        savedId = created.id;
        setContentId(created.id);
        router.replace(ROUTES.contentStudioDraft(created.id));
      }
      updateLocalDraft(initialDraft.id, {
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
      setStatusMessage('Draft saved');
    } catch (saveError) {
      setStatusMessage(
        saveError instanceof Error ? saveError.message : 'Unable to save this draft',
      );
    }
  }

  function handleSubmitForApproval() {
    submitForApproval(initialDraft.id, {
      title: draftTitle,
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

  async function handleOpenPublish() {
    publisher.reset();
    setPublishOpen(true);
    await publisher.loadAccount();
  }

  async function handleConfirmPublish() {
    if (!publisher.account) return;
    const result = await publisher.publish(
      {
        contentId,
        title: draftTitle,
        body,
        format,
        contentAngle: config.angle,
        suggestedAudience: config.targetAudience,
        writingStyle: toWritingStyle(config.tone),
      },
      publisher.account,
    );
    if (result) {
      setContentId(result.contentId);
    }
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

      {publisher.stage === 'published' ? (
        <StatusBanner
          tone="info"
          title="Published to LinkedIn"
          message={
            publisher.publishedUrl
              ? `This post is live at ${publisher.publishedUrl}`
              : 'This post is live on your connected LinkedIn profile.'
          }
        />
      ) : null}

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
            onPublishNow={handleOpenPublish}
            publishing={publisher.busy}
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

      <PublishNowModal
        open={publishOpen}
        onClose={() => {
          if (!publisher.busy) setPublishOpen(false);
        }}
        onConfirm={handleConfirmPublish}
        stage={publisher.stage}
        error={publisher.error}
        account={publisher.account}
        checkingAccount={publisher.checkingAccount}
        title={draftTitle}
        preview={body}
        publishedUrl={publisher.publishedUrl}
        requiresReconciliation={publisher.requiresReconciliation}
      />
    </div>
  );
}
