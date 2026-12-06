'use client';

import { useEffect, useState } from 'react';
import Link from 'next/link';
import { ArrowRight, Sparkles } from 'lucide-react';
import { PageHeader } from '@/components/layout/page-header';
import {
  ContentPipeline,
  OverviewKpiGrid,
  RecentActivity,
  RecommendedIdeas,
} from '@/components/dashboard';
import { DataTable, type TableColumn } from '@/components/tables/data-table';
import { ROUTES } from '@/lib/constants/routes';
import { listTrends } from '@/services/trends.service';
import type { TrendItem } from '@trendpilot/contracts';

const TRENDING_COLUMNS: TableColumn<TrendItem>[] = [
  {
    key: 'topic',
    header: 'Topic',
    render: (trend) => (
      <div className="flex flex-col">
        <span className="font-title text-title-md text-light-on-surface dark:text-dark-on-surface whitespace-nowrap">
          {trend.title}
        </span>
        <span className="font-body text-body-sm text-light-outline dark:text-dark-outline">
          {trend.category}
        </span>
      </div>
    ),
  },
  {
    key: 'score',
    header: 'Score',
    render: (trend) => (
      <span className="font-mono text-mono-sm px-2 py-0.5 rounded-xs bg-light-secondary-container text-light-on-secondary-container dark:bg-dark-secondary-container dark:text-dark-on-secondary-container tabular-nums">
        {trend.score}/100
      </span>
    ),
  },
  {
    key: 'momentum',
    header: 'Momentum',
    render: (trend) => (
      <span className="font-label text-label-md text-light-success-text dark:text-dark-success-text tabular-nums">
        {trend.momentumDelta}
      </span>
    ),
  },
  {
    key: 'sources',
    header: 'Sources',
    render: (trend) => (
      <span className="font-body text-body-sm text-light-on-surface-variant dark:text-dark-on-surface-variant tabular-nums">
        {trend.sourceCount}
      </span>
    ),
  },
  {
    key: 'detected',
    header: 'Detected',
    render: (trend) => (
      <span className="font-body text-body-sm text-light-outline dark:text-dark-outline tabular-nums">
        {trend.detectedLabel}
      </span>
    ),
  },
  {
    key: 'action',
    header: 'Action',
    align: 'right',
    render: (trend) => (
      <Link
        href={ROUTES.trendDetail(trend.id)}
        className="font-label text-label-lg text-light-secondary dark:text-dark-secondary hover:underline whitespace-nowrap"
      >
        View Details
      </Link>
    ),
  },
];

export default function OverviewPage() {
  const [trends, setTrends] = useState<TrendItem[]>([]);
  const [trendsLoading, setTrendsLoading] = useState(true);
  const [trendsError, setTrendsError] = useState<string | null>(null);

  useEffect(() => {
    let active = true;
    listTrends()
      .then((items) => {
        if (active) setTrends(items);
      })
      .catch((error: unknown) => {
        if (active) {
          setTrendsError(error instanceof Error ? error.message : 'Unable to load trending topics');
        }
      })
      .finally(() => {
        if (active) setTrendsLoading(false);
      });
    return () => {
      active = false;
    };
  }, []);

  return (
    <div className="flex flex-col gap-section">
      <PageHeader
        title="Good morning, Faisal"
        description="Here's what's happening across your content ecosystem."
        actions={
          <>
            <Link
              href={ROUTES.trends}
              className="inline-flex items-center justify-center gap-gutter-sm px-4 py-2 rounded-sm bg-light-surface-container-lowest text-light-on-surface border border-light-outline-variant dark:bg-dark-surface-container-lowest dark:text-dark-on-surface dark:border-dark-outline-variant hover:bg-light-surface-container-low dark:hover:bg-dark-surface-container-low transition-colors duration-state-change font-label text-label-lg"
            >
              Explore Trends
            </Link>
            <Link
              href={ROUTES.contentStudio}
              className="inline-flex items-center justify-center gap-gutter-sm px-4 py-2 rounded-sm bg-light-primary text-light-on-primary dark:bg-dark-primary dark:text-dark-on-primary hover:bg-light-primary-container dark:hover:bg-dark-primary-container transition-colors duration-state-change font-label text-label-lg"
            >
              <Sparkles className="w-4 h-4" aria-hidden="true" />
              <span>New Content Draft</span>
            </Link>
          </>
        }
      />

      <OverviewKpiGrid />

      <ContentPipeline />

      <section className="grid grid-cols-1 xl:grid-cols-12 gap-gutter-lg items-start">
        <div className="xl:col-span-8 flex flex-col gap-gutter-md">
          <div className="flex items-center justify-between">
            <h2 className="font-headline text-headline-md text-light-on-surface dark:text-dark-on-surface">
              Trending Topics
            </h2>
            <Link
              href={ROUTES.trends}
              className="inline-flex items-center gap-1 text-light-secondary dark:text-dark-secondary hover:underline"
            >
              <span className="font-label text-label-lg">View all trends</span>
              <ArrowRight className="w-3.5 h-3.5" aria-hidden="true" />
            </Link>
          </div>
          {trendsLoading ? (
            <p className="font-body text-body-sm text-light-outline dark:text-dark-outline">
              Loading trending topics...
            </p>
          ) : null}
          {trendsError ? (
            <p role="alert" className="font-body text-body-sm text-light-error dark:text-dark-error">
              {trendsError}
            </p>
          ) : null}
          <DataTable
            columns={TRENDING_COLUMNS}
            rows={trends}
            rowKey={(trend) => trend.id}
          />
        </div>

        <RecentActivity />
      </section>

      <RecommendedIdeas />
    </div>
  );
}
