'use client';

import { X } from 'lucide-react';
import { Button } from '@/components/ui/button';
import { siteConfig } from '@/config/site';
import type { ContentFormat } from '@trendpilot/contracts';

export function PostPreviewModal({
  open,
  onClose,
  content,
  format,
  imageUrl,
}: {
  open: boolean;
  onClose: () => void;
  content: string;
  format: ContentFormat;
  imageUrl?: string;
}) {
  if (!open) return null;

  return (
    <div
      role="dialog"
      aria-modal="true"
      aria-label="LinkedIn post preview"
      className="fixed inset-0 z-50 flex items-center justify-center p-4 bg-light-on-surface/40 dark:bg-black/60"
      onClick={onClose}
    >
      <div
        className="w-full max-w-lg rounded border border-light-outline-variant bg-light-surface-container-lowest dark:border-dark-outline-variant dark:bg-dark-surface-container-lowest p-5 flex flex-col gap-4"
        onClick={(e) => e.stopPropagation()}
      >
        <div className="flex items-center justify-between pb-3 border-b border-light-outline-variant dark:border-dark-outline-variant">
          <h3 className="font-headline text-headline-sm text-light-on-surface dark:text-dark-on-surface">
            LinkedIn Feed Preview
          </h3>
          <button
            type="button"
            onClick={onClose}
            aria-label="Close preview"
            className="p-1 rounded-xs text-light-outline hover:text-light-on-surface dark:hover:text-dark-on-surface"
          >
            <X className="w-4 h-4" />
          </button>
        </div>

        <div className="rounded-sm border border-light-outline-variant dark:border-dark-outline-variant bg-light-surface dark:bg-dark-surface p-4 flex flex-col gap-3">
          <div className="flex items-center gap-2.5">
            <img
              src={siteConfig.defaultUser.avatarUrl}
              alt={siteConfig.defaultUser.name}
              className="w-10 h-10 rounded-full object-cover border border-light-outline-variant dark:border-dark-outline-variant"
            />
            <div className="flex flex-col">
              <span className="font-label text-label-lg text-light-on-surface dark:text-dark-on-surface">
                {siteConfig.defaultUser.name}
              </span>
              <span className="font-body text-body-sm text-light-outline dark:text-dark-outline">
                {siteConfig.defaultUser.title} · Preview
              </span>
            </div>
          </div>

          <p className="font-body text-body-sm text-light-on-surface dark:text-dark-on-surface whitespace-pre-line max-h-64 overflow-y-auto">
            {content}
          </p>

          {format === 'image' && imageUrl ? (
            <div className="rounded-sm overflow-hidden border border-light-outline-variant dark:border-dark-outline-variant">
              <img
                src={imageUrl}
                alt="Attached post visual"
                className="w-full h-44 object-cover"
              />
            </div>
          ) : null}
        </div>

        <div className="flex justify-end">
          <Button variant="secondary" onClick={onClose}>
            Close Preview
          </Button>
        </div>
      </div>
    </div>
  );
}
