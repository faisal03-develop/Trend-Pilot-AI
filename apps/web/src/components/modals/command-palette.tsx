'use client';

import { useMemo, useState } from 'react';
import { useRouter } from 'next/navigation';
import { Search, TrendingUp, FileText, ArrowRight, X } from 'lucide-react';
import { useUiStore } from '@/stores/ui.store';
import { useContentStore } from '@/stores/content.store';
import { TREND_ITEMS } from '@/services/mock-data';
import { ROUTES } from '@/lib/constants/routes';

export function CommandPalette() {
  const router = useRouter();
  const open = useUiStore((s) => s.commandPaletteOpen);
  const setOpen = useUiStore((s) => s.setCommandPaletteOpen);
  const drafts = useContentStore((s) => s.drafts);
  const [query, setQuery] = useState('');

  const results = useMemo(() => {
    const q = query.trim().toLowerCase();
    const matchedTrends = TREND_ITEMS.filter(
      (t) => !q || t.title.toLowerCase().includes(q) || t.category.toLowerCase().includes(q),
    ).slice(0, 4);
    const matchedDrafts = drafts
      .filter((d) => !q || d.title.toLowerCase().includes(q) || d.trendTitle.toLowerCase().includes(q))
      .slice(0, 4);
    return { matchedTrends, matchedDrafts };
  }, [query, drafts]);

  if (!open) return null;

  function navigate(href: string) {
    setOpen(false);
    setQuery('');
    router.push(href);
  }

  return (
    <div
      role="dialog"
      aria-modal="true"
      aria-label="Search trends and drafts"
      className="fixed inset-0 z-50 flex items-start justify-center pt-20 px-4 bg-light-on-surface/40 dark:bg-black/60"
      onClick={() => setOpen(false)}
    >
      <div
        className="w-full max-w-xl rounded border border-light-outline-variant bg-light-surface-container-lowest dark:border-dark-outline-variant dark:bg-dark-surface-container-lowest shadow-lg overflow-hidden"
        onClick={(e) => e.stopPropagation()}
      >
        <div className="flex items-center gap-2.5 px-4 h-12 border-b border-light-outline-variant dark:border-dark-outline-variant">
          <Search className="w-4 h-4 text-light-outline dark:text-dark-outline shrink-0" aria-hidden="true" />
          <input
            autoFocus
            type="search"
            value={query}
            onChange={(e) => setQuery(e.target.value)}
            placeholder="Search trends, drafts, or jump to a section..."
            className="w-full bg-transparent border-none text-body-md text-light-on-surface dark:text-dark-on-surface placeholder:text-light-outline dark:placeholder:text-dark-outline focus:ring-0 p-0"
          />
          <button
            type="button"
            onClick={() => setOpen(false)}
            aria-label="Close search"
            className="p-1 rounded-xs text-light-outline dark:text-dark-outline hover:text-light-on-surface dark:hover:text-dark-on-surface"
          >
            <X className="w-4 h-4" aria-hidden="true" />
          </button>
        </div>

        <div className="max-h-96 overflow-y-auto p-3 flex flex-col gap-4">
          <div className="flex flex-col gap-1">
            <span className="px-2 font-label text-label-sm uppercase tracking-wider text-light-outline dark:text-dark-outline">
              Trends
            </span>
            {results.matchedTrends.map((trend) => (
              <button
                key={trend.id}
                type="button"
                onClick={() => navigate(ROUTES.trendDetail(trend.id))}
                className="w-full flex items-center justify-between gap-3 px-2.5 py-2 rounded-sm text-left hover:bg-light-surface-container-low dark:hover:bg-dark-surface-container-low"
              >
                <span className="flex items-center gap-2.5 min-w-0">
                  <TrendingUp className="w-4 h-4 text-light-secondary dark:text-dark-secondary shrink-0" />
                  <span className="font-body text-body-sm text-light-on-surface dark:text-dark-on-surface truncate">
                    {trend.title}
                  </span>
                </span>
                <span className="font-mono text-mono-sm text-light-outline dark:text-dark-outline shrink-0">
                  {trend.score}/100
                </span>
              </button>
            ))}
          </div>

          <div className="flex flex-col gap-1">
            <span className="px-2 font-label text-label-sm uppercase tracking-wider text-light-outline dark:text-dark-outline">
              Drafts
            </span>
            {results.matchedDrafts.map((draft) => (
              <button
                key={draft.id}
                type="button"
                onClick={() => navigate(ROUTES.contentStudioDraft(draft.id))}
                className="w-full flex items-center justify-between gap-3 px-2.5 py-2 rounded-sm text-left hover:bg-light-surface-container-low dark:hover:bg-dark-surface-container-low"
              >
                <span className="flex items-center gap-2.5 min-w-0">
                  <FileText className="w-4 h-4 text-light-outline dark:text-dark-outline shrink-0" />
                  <span className="font-body text-body-sm text-light-on-surface dark:text-dark-on-surface truncate">
                    {draft.title}
                  </span>
                </span>
                <ArrowRight className="w-3.5 h-3.5 text-light-outline dark:text-dark-outline shrink-0" />
              </button>
            ))}
          </div>
        </div>
      </div>
    </div>
  );
}
