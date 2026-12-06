'use client';

import { useEffect, useState } from 'react';
import type { TrendItem } from '@trendpilot/contracts';
import { StatusBanner } from '@/components/feedback/status-banner';
import { ExploreTrendsView } from './explore-trends-view';
import { listTrends } from '@/services/trends.service';

export function TrendsPageView() {
  const [trends, setTrends] = useState<TrendItem[] | null>(null);
  const [error, setError] = useState<string | null>(null);

  useEffect(() => {
    let active = true;
    listTrends()
      .then((items) => {
        if (active) setTrends(items);
      })
      .catch((loadError: unknown) => {
        if (active) {
          setError(loadError instanceof Error ? loadError.message : 'Unable to load trends');
        }
      });
    return () => {
      active = false;
    };
  }, []);

  if (error) {
    return <StatusBanner tone="warning" title="Trends unavailable" message={error} />;
  }

  if (trends === null) {
    return (
      <p className="font-body text-body-sm text-light-outline dark:text-dark-outline">
        Loading trends…
      </p>
    );
  }

  return <ExploreTrendsView initialTrends={trends} />;
}
