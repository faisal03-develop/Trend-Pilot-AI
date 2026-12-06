import Link from 'next/link';
import { Sparkles } from 'lucide-react';
import type { TrendItem } from '@trendpilot/contracts';
import { TrendTrajectoryChart } from '@/components/charts/trend-trajectory-chart';
import { SourceProvenanceList } from '@/components/research/source-provenance-list';
import { ROUTES } from '@/lib/constants/routes';
import { formatTrendScore } from '@/lib/formatters/numbers';

export function TrendDetailPanel({
  trend,
  sticky = true,
}: {
  trend: TrendItem;
  sticky?: boolean;
}) {
  return (
    <aside
      aria-label="Trend details"
      className={`rounded border border-light-outline-variant bg-light-surface-container-lowest dark:border-dark-outline-variant dark:bg-dark-surface-container-lowest p-6 flex flex-col gap-5 ${
        sticky ? 'xl:sticky xl:top-20' : ''
      }`}
    >
      <header className="flex items-start justify-between gap-4 pb-4 border-b border-light-outline-variant dark:border-dark-outline-variant">
        <div className="flex flex-col gap-1">
          <span className="font-label text-label-md text-light-secondary dark:text-dark-secondary">
            {trend.category}
          </span>
          <h2 className="font-headline text-headline-lg text-light-on-surface dark:text-dark-on-surface">
            {trend.title}
          </h2>
        </div>
        <span className="font-mono text-mono-sm px-2.5 py-1 rounded-xs bg-light-secondary-container text-light-on-secondary-container dark:bg-dark-secondary-container dark:text-dark-on-secondary-container tabular-nums shrink-0">
          {formatTrendScore(trend.score)}
        </span>
      </header>

      <div className="flex flex-col gap-2">
        <h3 className="font-label text-label-lg text-light-on-surface dark:text-dark-on-surface">
          Trend Summary
        </h3>
        <p className="font-body text-body-md text-light-on-surface-variant dark:text-dark-on-surface-variant">
          {trend.summary}
        </p>
      </div>

      <div className="flex flex-col gap-2 p-3.5 rounded-sm bg-light-surface-container-low dark:bg-dark-surface-container-low">
        <h3 className="font-label text-label-lg text-light-on-surface dark:text-dark-on-surface">
          Why This Is Trending
        </h3>
        <p className="font-body text-body-sm text-light-on-surface-variant dark:text-dark-on-surface-variant">
          {trend.whyTrending}
        </p>
      </div>

      {/* Score Breakdown */}
      <div className="grid grid-cols-3 gap-3">
        <div className="p-3 rounded-sm border border-light-outline-variant dark:border-dark-outline-variant flex flex-col gap-0.5">
          <span className="font-label text-label-sm text-light-outline dark:text-dark-outline">
            Velocity
          </span>
          <span className="font-headline text-headline-md text-light-on-surface dark:text-dark-on-surface tabular-nums">
            {trend.breakdown.velocity}
          </span>
        </div>
        <div className="p-3 rounded-sm border border-light-outline-variant dark:border-dark-outline-variant flex flex-col gap-0.5">
          <span className="font-label text-label-sm text-light-outline dark:text-dark-outline">
            Sources
          </span>
          <span className="font-headline text-headline-md text-light-on-surface dark:text-dark-on-surface tabular-nums">
            {trend.breakdown.diversity}
          </span>
        </div>
        <div className="p-3 rounded-sm border border-light-outline-variant dark:border-dark-outline-variant flex flex-col gap-0.5">
          <span className="font-label text-label-sm text-light-outline dark:text-dark-outline">
            Engagement
          </span>
          <span className="font-headline text-headline-md text-light-on-surface dark:text-dark-on-surface tabular-nums">
            {trend.breakdown.engagement}
          </span>
        </div>
      </div>

      {/* Historical Interest Chart */}
      <div className="flex flex-col gap-2">
        <div className="flex items-center justify-between">
          <h3 className="font-label text-label-lg text-light-on-surface dark:text-dark-on-surface">
            7-Day Interest Trajectory
          </h3>
          <span className="font-label text-label-sm text-light-success-text dark:text-dark-success-text tabular-nums">
            {trend.momentumDelta} WoW
          </span>
        </div>
        <TrendTrajectoryChart values={trend.trajectory} />
      </div>

      <SourceProvenanceList sources={trend.sources} />

      {/* Related Topics */}
      <div className="flex flex-col gap-2">
        <h3 className="font-label text-label-lg text-light-on-surface dark:text-dark-on-surface">
          Related Topics
        </h3>
        <div className="flex flex-wrap gap-1.5">
          {trend.relatedTopics.map((topic) => (
            <span
              key={topic}
              className="font-label text-label-md px-2.5 py-1 rounded-xs border border-light-outline-variant dark:border-dark-outline-variant text-light-on-surface-variant dark:text-dark-on-surface-variant"
            >
              {topic}
            </span>
          ))}
        </div>
      </div>

      {/* Primary Action */}
      <Link
        href={`${ROUTES.contentStudio}?trend=${encodeURIComponent(trend.id)}`}
        className="w-full inline-flex items-center justify-center gap-gutter-sm px-4 py-2.5 rounded-sm bg-light-primary text-light-on-primary dark:bg-dark-primary dark:text-dark-on-primary hover:bg-light-primary-container dark:hover:bg-dark-primary-container transition-colors duration-state-change font-label text-label-lg"
      >
        <Sparkles className="w-4 h-4" aria-hidden="true" />
        <span>Generate Content Ideas</span>
      </Link>
    </aside>
  );
}
