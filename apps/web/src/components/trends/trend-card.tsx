'use client';

import type { TrendItem } from '@trendpilot/contracts';
import { Badge } from '@/components/ui/badge';
import { Sparkline } from '@/components/charts/sparkline';
import { LIFECYCLE_BADGE_MAP } from '@/lib/constants/design';
import { cn } from '@/lib/utils';

export function TrendCard({
  trend,
  active,
  onSelect,
}: {
  trend: TrendItem;
  active: boolean;
  onSelect: (trend: TrendItem) => void;
}) {
  const lifecycleBadge = LIFECYCLE_BADGE_MAP[trend.lifecycle];
  const sparkPoints = trend.sparkline
    .map((y, idx) => `${2 + idx * 12},${y}`)
    .join(' ');

  return (
    <div
      role="button"
      tabIndex={0}
      onClick={() => onSelect(trend)}
      onKeyDown={(e) => {
        if (e.key === 'Enter' || e.key === ' ') {
          e.preventDefault();
          onSelect(trend);
        }
      }}
      className={cn(
        'rounded border bg-light-surface-container-lowest dark:bg-dark-surface-container-lowest p-5 flex flex-col gap-3 cursor-pointer transition-colors duration-state-change focus-visible:outline-none focus-visible:ring-2 focus-visible:ring-light-secondary dark:focus-visible:ring-dark-secondary',
        active
          ? 'border-light-secondary dark:border-dark-secondary'
          : 'border-light-outline-variant dark:border-dark-outline-variant hover:border-light-secondary dark:hover:border-dark-secondary',
      )}
    >
      <div className="flex items-start justify-between gap-4">
        <div className="flex flex-col gap-1">
          <div className="flex flex-wrap items-center gap-2">
            <h2 className="font-headline text-headline-md text-light-on-surface dark:text-dark-on-surface">
              {trend.title}
            </h2>
            <Badge variant={lifecycleBadge.variant}>{lifecycleBadge.label}</Badge>
          </div>
          <span className="font-body text-body-sm text-light-outline dark:text-dark-outline">
            {trend.category} · {trend.sourceCount} sources · {trend.updatedLabel}
          </span>
        </div>

        <div className="flex items-center gap-3 shrink-0">
          <Sparkline
            points={sparkPoints}
            width={64}
            height={24}
            className="text-light-secondary dark:text-dark-secondary hidden sm:block"
          />
          <div className="flex flex-col items-end">
            <span className="font-mono text-mono-sm px-2 py-0.5 rounded-xs bg-light-secondary-container text-light-on-secondary-container dark:bg-dark-secondary-container dark:text-dark-on-secondary-container tabular-nums">
              {trend.score}/100
            </span>
            <span className="font-label text-label-sm text-light-success-text dark:text-dark-success-text tabular-nums mt-1">
              {trend.momentumDelta}
            </span>
          </div>
        </div>
      </div>

      <p className="font-body text-body-md text-light-on-surface-variant dark:text-dark-on-surface-variant text-pretty">
        {trend.summary}
      </p>
    </div>
  );
}
