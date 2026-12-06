import Link from 'next/link';
import { notFound } from 'next/navigation';
import { ArrowLeft } from 'lucide-react';
import { PageHeader } from '@/components/layout/page-header';
import { TrendDetailPanel } from '@/components/trends/trend-detail-panel';
import { ROUTES } from '@/lib/constants/routes';
import { getTrendById } from '@/services/trends.service';

export default async function TrendDetailPage({
  params,
}: {
  params: Promise<{ trendId: string }>;
}) {
  const { trendId } = await params;
  const trend = await getTrendById(trendId);
  if (!trend) notFound();

  return (
    <div className="flex flex-col gap-gutter-lg">
      <PageHeader
        title={trend.title}
        description={`${trend.category} · ${trend.sourceCount} sources · ${trend.updatedLabel}`}
        actions={
          <Link
            href={ROUTES.trends}
            className="inline-flex items-center gap-1.5 px-3 py-2 rounded-sm border border-light-outline-variant bg-light-surface-container-lowest dark:border-dark-outline-variant dark:bg-dark-surface-container-lowest font-label text-label-lg text-light-on-surface dark:text-dark-on-surface hover:bg-light-surface-container-low dark:hover:bg-dark-surface-container-low"
          >
            <ArrowLeft className="w-4 h-4" aria-hidden="true" />
            <span>Back to Explore Trends</span>
          </Link>
        }
      />

      <div className="grid grid-cols-1 xl:grid-cols-12 gap-gutter-lg items-start">
        <div className="xl:col-span-7 flex flex-col gap-4">
          <div className="rounded border border-light-outline-variant bg-light-surface-container-lowest dark:border-dark-outline-variant dark:bg-dark-surface-container-lowest p-6 flex flex-col gap-4">
            <h2 className="font-headline text-headline-md text-light-on-surface dark:text-dark-on-surface">
              Content Opportunities
            </h2>
            <ul className="flex flex-col gap-3">
              {trend.opportunities.map((opp) => (
                <li
                  key={opp}
                  className="p-3.5 rounded-sm border border-light-outline-variant dark:border-dark-outline-variant bg-light-surface-container-low dark:bg-dark-surface-container-low font-body text-body-md text-light-on-surface dark:text-dark-on-surface"
                >
                  {opp}
                </li>
              ))}
            </ul>
          </div>
        </div>
        <div className="xl:col-span-5">
          <TrendDetailPanel trend={trend} sticky={false} />
        </div>
      </div>
    </div>
  );
}
