'use client';

import Link from 'next/link';
import { ArrowRight, ArrowUpRight } from 'lucide-react';
import { Badge } from '@/components/ui/badge';
import { Sparkline } from '@/components/charts/sparkline';
import { OVERVIEW_KPIS } from '@/services/mock-data';
import { useContentStore } from '@/stores/content.store';

export function OverviewKpiGrid() {
  const drafts = useContentStore((s) => s.drafts);
  const awaitingCount = drafts.filter((d) => d.status === 'awaiting_approval').length;

  return (
    <section
      aria-label="Key metrics"
      className="grid grid-cols-1 sm:grid-cols-2 xl:grid-cols-4 gap-gutter-md items-stretch"
    >
      {OVERVIEW_KPIS.map((kpi) => {
        const displayValue =
          kpi.id === 'awaiting-approval' ? String(awaitingCount) : kpi.value;

        return (
          <article
            key={kpi.id}
            className="h-full rounded border border-light-outline-variant bg-light-surface-container-lowest dark:border-dark-outline-variant dark:bg-dark-surface-container-lowest p-5 flex flex-col justify-between gap-gutter-sm"
          >
            <header className="flex items-center justify-between gap-gutter-sm">
              <h2 className="font-label text-label-md text-light-on-surface-variant dark:text-dark-on-surface-variant whitespace-nowrap">
                {kpi.label}
              </h2>
              {kpi.delta ? (
                <span className="inline-flex items-center gap-1 font-label text-label-md text-light-success-text dark:text-dark-success-text tabular-nums shrink-0">
                  <ArrowUpRight className="w-3.5 h-3.5" aria-hidden="true" />
                  {kpi.delta}
                </span>
              ) : kpi.badgeText ? (
                <Badge variant="warning">{kpi.badgeText}</Badge>
              ) : null}
            </header>

            <div className="flex items-end justify-between gap-gutter-md">
              <div className="flex flex-col gap-0.5">
                <p className="font-display text-display-lg-mobile lg:text-display-lg text-light-on-surface dark:text-dark-on-surface tabular-nums">
                  {displayValue}
                </p>
                <span className="font-body text-body-sm text-light-outline dark:text-dark-outline">
                  {kpi.comparison}
                </span>
              </div>

              {kpi.sparklinePoints ? (
                <Sparkline points={kpi.sparklinePoints} />
              ) : kpi.actionHref ? (
                <Link
                  href={kpi.actionHref}
                  className="inline-flex items-center gap-1 text-light-secondary dark:text-dark-secondary hover:underline shrink-0"
                >
                  <span className="font-label text-label-md">{kpi.actionLabel}</span>
                  <ArrowRight className="w-3.5 h-3.5" aria-hidden="true" />
                </Link>
              ) : null}
            </div>
          </article>
        );
      })}
    </section>
  );
}
