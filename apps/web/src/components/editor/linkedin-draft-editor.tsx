'use client';

import { Eye, RotateCw, Send } from 'lucide-react';
import { Badge } from '@/components/ui/badge';
import { Button } from '@/components/ui/button';
import { Textarea } from '@/components/ui/input';
import { LINKEDIN_MAX_CHARS } from '@/lib/constants/design';
import { formatCharacterCount } from '@/lib/formatters/numbers';

export function LinkedInDraftEditor({
  body,
  qualityScore,
  suggestedHashtags,
  statusMessage,
  onBodyChange,
  onAddHashtag,
  onRegenerate,
  onSaveDraft,
  onPreview,
  onSubmitForApproval,
  onPublishNow,
  publishing = false,
}: {
  body: string;
  qualityScore: number;
  suggestedHashtags: string[];
  statusMessage?: string | null;
  onBodyChange: (next: string) => void;
  onAddHashtag: (tag: string) => void;
  onRegenerate: () => void;
  onSaveDraft: () => void;
  onPreview: () => void;
  onSubmitForApproval: () => void;
  onPublishNow: () => void;
  publishing?: boolean;
}) {
  const overLimit = body.length > LINKEDIN_MAX_CHARS;

  return (
    <div className="rounded border border-light-outline-variant bg-light-surface-container-lowest dark:border-dark-outline-variant dark:bg-dark-surface-container-lowest p-5 flex flex-col gap-4">
      <div className="flex flex-wrap items-center justify-between gap-2 pb-3 border-b border-light-outline-variant dark:border-dark-outline-variant">
        <div className="flex items-center gap-2">
          <span className="font-headline text-headline-sm text-light-on-surface dark:text-dark-on-surface">
            LinkedIn Draft Editor
          </span>
          <Badge variant="success">Quality {qualityScore}/100</Badge>
        </div>
        <span
          className={`font-mono text-mono-sm tabular-nums ${
            overLimit
              ? 'text-light-error dark:text-dark-error'
              : 'text-light-outline dark:text-dark-outline'
          }`}
        >
          {formatCharacterCount(body.length, LINKEDIN_MAX_CHARS)}
        </span>
      </div>

      <Textarea
        id="post-editor"
        rows={10}
        aria-label="LinkedIn post editor"
        value={body}
        onChange={(e) => onBodyChange(e.target.value)}
      />

      {/* Hashtag Suggestions */}
      <div className="flex flex-wrap items-center gap-2">
        <span className="font-label text-label-sm text-light-outline dark:text-dark-outline">
          Suggested tags:
        </span>
        {suggestedHashtags.map((tag) => (
          <button
            key={tag}
            type="button"
            onClick={() => onAddHashtag(tag)}
            className="font-mono text-mono-sm px-2 py-0.5 rounded-xs bg-light-surface-container-low dark:bg-dark-surface-container-low text-light-on-surface-variant dark:text-dark-on-surface-variant hover:border-light-secondary border border-transparent transition-colors duration-state-change"
          >
            {tag}
          </button>
        ))}
        {statusMessage ? (
          <span className="ml-auto font-label text-label-sm text-light-success-text dark:text-dark-success-text">
            {statusMessage}
          </span>
        ) : null}
      </div>

      {/* Editor Action Bar */}
      <div className="pt-3 border-t border-light-outline-variant dark:border-dark-outline-variant flex flex-wrap items-center justify-between gap-3">
        <div className="flex items-center gap-2">
          <Button variant="tertiary" onClick={onRegenerate}>
            <RotateCw className="w-3.5 h-3.5" aria-hidden="true" />
            <span>Regenerate</span>
          </Button>
          <Button variant="secondary" onClick={onSaveDraft}>
            Save Draft
          </Button>
        </div>

        <div className="flex flex-wrap items-center gap-2">
          <Button variant="secondary" onClick={onPreview}>
            <Eye className="w-3.5 h-3.5" aria-hidden="true" />
            <span>Preview Post</span>
          </Button>
          <Button variant="secondary" onClick={onSubmitForApproval}>
            Submit for Approval
          </Button>
          <Button variant="accent" onClick={onPublishNow} disabled={publishing}>
            <Send className="w-3.5 h-3.5" aria-hidden="true" />
            <span>{publishing ? 'Publishing…' : 'Publish Now'}</span>
          </Button>
        </div>
      </div>
    </div>
  );
}
