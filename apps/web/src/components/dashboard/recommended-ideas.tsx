import Link from 'next/link';
import { ArrowRight } from 'lucide-react';
import { FORMAT_LABELS } from '@/lib/constants/design';
import { ROUTES } from '@/lib/constants/routes';
import { RECOMMENDED_IDEAS } from '@/services/mock-data';

export function RecommendedIdeas() {
  return (
    <section aria-label="Recommended content ideas" className="flex flex-col gap-gutter-md">
      <div className="flex items-center justify-between">
        <h2 className="font-headline text-headline-md text-light-on-surface dark:text-dark-on-surface">
          Recommended Content Ideas
        </h2>
        <span className="font-body text-body-sm text-light-outline dark:text-dark-outline">
          Curated from high-velocity trends
        </span>
      </div>

      <div className="grid grid-cols-1 md:grid-cols-3 gap-gutter-md items-stretch">
        {RECOMMENDED_IDEAS.map((idea) => (
          <article
            key={idea.id}
            className="h-full rounded border border-light-outline-variant bg-light-surface-container-lowest dark:border-dark-outline-variant dark:bg-dark-surface-container-lowest p-5 flex flex-col justify-between gap-gutter-md"
          >
            <div className="flex flex-col gap-2">
              <div className="flex items-center justify-between gap-2">
                <span className="font-label text-label-md text-light-secondary dark:text-dark-secondary">
                  {idea.trendTitle}
                </span>
                <span className="font-label text-label-sm text-light-outline dark:text-dark-outline">
                  {FORMAT_LABELS[idea.format]}
                </span>
              </div>
              <h3 className="font-headline text-headline-sm text-light-on-surface dark:text-dark-on-surface text-balance">
                {idea.title}
              </h3>
              <p className="font-body text-body-sm text-light-on-surface-variant dark:text-dark-on-surface-variant text-pretty">
                {idea.rationale}
              </p>
            </div>
            <footer className="pt-3 border-t border-light-outline-variant dark:border-dark-outline-variant flex items-center justify-between">
              <span className="font-mono text-mono-sm text-light-outline dark:text-dark-outline">
                Score {idea.score}
              </span>
              <Link
                href={`${ROUTES.contentStudio}?trend=${encodeURIComponent(idea.trendId)}&format=${idea.format}`}
                className="inline-flex items-center gap-1 text-light-secondary dark:text-dark-secondary hover:underline"
              >
                <span className="font-label text-label-lg">Draft in Studio</span>
                <ArrowRight className="w-3.5 h-3.5" aria-hidden="true" />
              </Link>
            </footer>
          </article>
        ))}
      </div>
    </section>
  );
}
