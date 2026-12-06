'use client';

import { useMemo, useState } from 'react';
import { Search } from 'lucide-react';
import type { TrendItem } from '@trendpilot/contracts';
import { PageHeader } from '@/components/layout/page-header';
import { Input, Select } from '@/components/ui/input';
import { EmptyState } from '@/components/feedback/empty-state';
import { TrendCard, TrendDetailPanel } from '@/components/trends';
import { filterTrendsSync } from '@/services/trends.service';
import { Button } from '@/components/ui/button';

export function ExploreTrendsView({ initialTrends }: { initialTrends: TrendItem[] }) {
  const [query, setQuery] = useState('');
  const [category, setCategory] = useState('All Categories');
  const [lifecycle, setLifecycle] = useState('Lifecycle: All');
  const [dateRange, setDateRange] = useState('Last 7 days');
  const [scoreFilter, setScoreFilter] = useState('Score: 70+');
  const [source, setSource] = useState('Source: All');
  const [selectedId, setSelectedId] = useState<string>(initialTrends[0]?.id ?? '');

  const filtered = useMemo(() => {
    const minScore =
      scoreFilter === 'Score: 85+' ? 85 : scoreFilter === 'Score: 70+' ? 70 : undefined;
    return filterTrendsSync(initialTrends, {
      query,
      category,
      lifecycle,
      minScore,
      source,
    });
  }, [initialTrends, query, category, lifecycle, scoreFilter, source]);

  const activeTrend =
    filtered.find((t) => t.id === selectedId) ?? filtered[0] ?? initialTrends[0];

  function resetFilters() {
    setQuery('');
    setCategory('All Categories');
    setLifecycle('Lifecycle: All');
    setDateRange('Last 7 days');
    setScoreFilter('Score: All');
    setSource('Source: All');
  }

  return (
    <div className="flex flex-col gap-gutter-lg">
      <PageHeader
        title="Explore Trends"
        description="Discover emerging topics and identify opportunities worth talking about."
        actions={
          <span className="font-body text-body-sm text-light-outline dark:text-dark-outline tabular-nums">
            Last synced 6m ago · 5 active sources
          </span>
        }
      />

      {/* Search & Filtering Toolbar */}
      <section
        aria-label="Filter trends"
        className="rounded border border-light-outline-variant bg-light-surface-container-lowest dark:border-dark-outline-variant dark:bg-dark-surface-container-lowest p-4 flex flex-col lg:flex-row lg:items-center justify-between gap-3"
      >
        <div className="relative flex-1 min-w-[220px]">
          <Search
            className="w-4 h-4 text-light-outline dark:text-dark-outline absolute left-3 top-1/2 -translate-y-1/2 pointer-events-none"
            aria-hidden="true"
          />
          <Input
            type="search"
            value={query}
            onChange={(e) => setQuery(e.target.value)}
            placeholder="Filter topics by keyword..."
            aria-label="Filter topics"
            className="pl-9"
          />
        </div>

        <div className="flex flex-wrap items-center gap-2">
          <Select aria-label="Category" value={category} onChange={(e) => setCategory(e.target.value)}>
            <option>All Categories</option>
            <option>AI &amp; Machine Learning</option>
            <option>Software Engineering</option>
            <option>Web Development</option>
            <option>Technology News</option>
          </Select>

          <Select aria-label="Lifecycle" value={lifecycle} onChange={(e) => setLifecycle(e.target.value)}>
            <option>Lifecycle: All</option>
            <option>Emerging</option>
            <option>Growing</option>
            <option>Peaking</option>
            <option>Declining</option>
          </Select>

          <Select aria-label="Date range" value={dateRange} onChange={(e) => setDateRange(e.target.value)}>
            <option>Last 7 days</option>
            <option>Last 24 hours</option>
            <option>Last 30 days</option>
          </Select>

          <Select aria-label="Trend score" value={scoreFilter} onChange={(e) => setScoreFilter(e.target.value)}>
            <option>Score: 70+</option>
            <option>Score: 85+</option>
            <option>Score: All</option>
          </Select>

          <Select aria-label="Source" value={source} onChange={(e) => setSource(e.target.value)}>
            <option>Source: All</option>
            <option>Hacker News</option>
            <option>Reddit</option>
            <option>Google Trends</option>
            <option>YouTube</option>
            <option>GitHub</option>
          </Select>
        </div>
      </section>

      {/* Master-Detail Grid */}
      {filtered.length === 0 ? (
        <EmptyState
          title="No matching trends"
          description="Try broadening your category, lifecycle, or minimum trend score filters."
          action={
            <Button variant="secondary" onClick={resetFilters}>
              Reset filters
            </Button>
          }
        />
      ) : (
        <section className="grid grid-cols-1 xl:grid-cols-12 gap-gutter-lg items-start">
          <div className="xl:col-span-7 flex flex-col gap-gutter-md">
            {filtered.map((trend) => (
              <TrendCard
                key={trend.id}
                trend={trend}
                active={activeTrend?.id === trend.id}
                onSelect={(item) => setSelectedId(item.id)}
              />
            ))}
          </div>

          <div className="xl:col-span-5">
            {activeTrend ? <TrendDetailPanel trend={activeTrend} /> : null}
          </div>
        </section>
      )}
    </div>
  );
}
