'use client';

import { useState } from 'react';
import Link from 'next/link';
import { Sparkles } from 'lucide-react';
import { PageHeader } from '@/components/layout/page-header';
import { Select } from '@/components/ui/input';
import { Badge } from '@/components/ui/badge';
import { ImpressionsChart } from '@/components/charts/impressions-chart';
import { DataTable, type TableColumn } from '@/components/tables/data-table';
import { FORMAT_LABELS } from '@/lib/constants/design';
import { ROUTES } from '@/lib/constants/routes';
import { formatInteger, formatPercent } from '@/lib/formatters/numbers';
import {
  AI_RECOMMENDATIONS,
  ANALYTICS_KPIS,
  FORMAT_PERFORMANCE,
  TOP_PERFORMING_POSTS,
} from '@/services/mock-data';
import type { TopPostMetric } from '@trendpilot/contracts';

const TOP_POST_COLUMNS: TableColumn<TopPostMetric>[] = [
  {
    key: 'title',
    header: 'Post Preview',
    render: (post) => (
      <Link
        href={ROUTES.publishedPost(post.postId)}
        className="font-body text-body-md text-light-on-surface dark:text-dark-on-surface font-medium hover:underline"
      >
        {post.title}
      </Link>
    ),
  },
  {
    key: 'format',
    header: 'Format',
    render: (post) => (
      <span className="font-label text-label-md text-light-outline dark:text-dark-outline">
        {FORMAT_LABELS[post.format]}
      </span>
    ),
  },
  {
    key: 'impressions',
    header: 'Impressions',
    render: (post) => (
      <span className="font-mono text-mono-sm text-light-on-surface dark:text-dark-on-surface tabular-nums">
        {formatInteger(post.impressions)}
      </span>
    ),
  },
  {
    key: 'engagementRate',
    header: 'Eng. Rate',
    align: 'right',
    render: (post) => (
      <span className="font-mono text-mono-sm text-light-success-text dark:text-dark-success-text tabular-nums">
        {formatPercent(post.engagementRate)}
      </span>
    ),
  },
];

export function AnalyticsView() {
  const [timeframe, setTimeframe] = useState('Last 30 days');

  return (
    <div className="flex flex-col gap-gutter-lg">
      <PageHeader
        title="Content Analytics"
        description="Understand what resonates with your audience."
        actions={
          <Select
            aria-label="Timeframe"
            value={timeframe}
            onChange={(e) => setTimeframe(e.target.value)}
          >
            <option>Last 30 days</option>
            <option>Last 7 days</option>
            <option>Last 90 days</option>
          </Select>
        }
      />

      {/* A. Performance KPI Cards (5) */}
      <section
        aria-label="Performance metrics"
        className="grid grid-cols-1 sm:grid-cols-2 lg:grid-cols-5 gap-gutter-md items-stretch"
      >
        {ANALYTICS_KPIS.map((kpi) => (
          <article
            key={kpi.id}
            className="h-full rounded border border-light-outline-variant bg-light-surface-container-lowest dark:border-dark-outline-variant dark:bg-dark-surface-container-lowest p-4 flex flex-col justify-between gap-2"
          >
            <span className="font-label text-label-md text-light-on-surface-variant dark:text-dark-on-surface-variant">
              {kpi.label}
            </span>
            <p className="font-headline text-headline-lg text-light-on-surface dark:text-dark-on-surface tabular-nums">
              {kpi.value}
            </p>
            <span
              className={`font-label text-label-sm tabular-nums ${
                kpi.positive
                  ? 'text-light-success-text dark:text-dark-success-text'
                  : 'text-light-outline dark:text-dark-outline'
              }`}
            >
              {kpi.delta}
            </span>
          </article>
        ))}
      </section>

      {/* B. Charts Grid */}
      <section className="grid grid-cols-1 xl:grid-cols-12 gap-gutter-lg items-stretch">
        <div className="xl:col-span-8 rounded border border-light-outline-variant bg-light-surface-container-lowest dark:border-dark-outline-variant dark:bg-dark-surface-container-lowest p-5 flex flex-col gap-4">
          <div className="flex items-center justify-between">
            <h2 className="font-headline text-headline-md text-light-on-surface dark:text-dark-on-surface">
              Impressions &amp; Engagement Over Time
            </h2>
            <span className="font-label text-label-sm text-light-outline dark:text-dark-outline">
              Measured LinkedIn telemetry · {timeframe}
            </span>
          </div>
          <ImpressionsChart />
        </div>

        <div className="xl:col-span-4 rounded border border-light-outline-variant bg-light-surface-container-lowest dark:border-dark-outline-variant dark:bg-dark-surface-container-lowest p-5 flex flex-col justify-between gap-4">
          <h2 className="font-headline text-headline-md text-light-on-surface dark:text-dark-on-surface">
            Performance by Format
          </h2>

          <div className="flex flex-col gap-4">
            {FORMAT_PERFORMANCE.map((item, idx) => (
              <div key={item.format} className="flex flex-col gap-1.5">
                <div className="flex justify-between font-label text-label-md">
                  <span className="text-light-on-surface dark:text-dark-on-surface">
                    {item.label}
                  </span>
                  <span
                    className={`tabular-nums ${
                      idx === 0
                        ? 'text-light-secondary dark:text-dark-secondary'
                        : 'text-light-on-surface-variant dark:text-dark-on-surface-variant'
                    }`}
                  >
                    {formatPercent(item.engagementRate)} eng.
                  </span>
                </div>
                <div className="w-full h-2 rounded-full bg-light-surface-variant dark:bg-dark-surface-variant overflow-hidden">
                  <div
                    style={{ width: `${item.widthPercent}%` }}
                    className={`h-full ${
                      idx === 0
                        ? 'bg-light-secondary dark:bg-dark-secondary'
                        : idx === 1
                          ? 'bg-light-primary dark:bg-dark-primary'
                          : 'bg-light-outline dark:bg-dark-outline'
                    }`}
                  />
                </div>
              </div>
            ))}
          </div>

          <p className="font-body text-body-sm text-light-outline dark:text-dark-outline">
            Measured across 19 posts · Best day: Tuesday (08:30–10:00)
          </p>
        </div>
      </section>

      {/* C. Top Performing Posts & D. AI Performance Insights */}
      <section className="grid grid-cols-1 xl:grid-cols-12 gap-gutter-lg items-start">
        <div className="xl:col-span-8 flex flex-col gap-gutter-md">
          <h2 className="font-headline text-headline-md text-light-on-surface dark:text-dark-on-surface">
            Top Performing Posts
          </h2>
          <DataTable
            columns={TOP_POST_COLUMNS}
            rows={TOP_PERFORMING_POSTS}
            rowKey={(p) => p.id}
          />
        </div>

        <aside
          aria-label="AI performance insights"
          className="xl:col-span-4 rounded border border-light-secondary bg-light-surface-container-lowest dark:border-dark-secondary dark:bg-dark-surface-container-lowest p-5 flex flex-col gap-4"
        >
          <div className="flex items-center justify-between pb-3 border-b border-light-outline-variant dark:border-dark-outline-variant">
            <div className="flex items-center gap-2">
              <Sparkles className="w-4 h-4 text-light-secondary dark:text-dark-secondary" aria-hidden="true" />
              <h2 className="font-headline text-headline-sm text-light-on-surface dark:text-dark-on-surface">
                AI Recommendations
              </h2>
            </div>
            <Badge variant="numeric">Advisory</Badge>
          </div>

          <div className="flex flex-col gap-3">
            {AI_RECOMMENDATIONS.map((rec) => (
              <div
                key={rec.id}
                className="p-3 rounded-sm bg-light-surface-container-low dark:bg-dark-surface-container-low flex flex-col gap-1"
              >
                <span className="font-label text-label-md text-light-on-surface dark:text-dark-on-surface">
                  {rec.title}
                </span>
                <p className="font-body text-body-sm text-light-on-surface-variant dark:text-dark-on-surface-variant">
                  {rec.description}
                </p>
              </div>
            ))}
          </div>
        </aside>
      </section>
    </div>
  );
}
