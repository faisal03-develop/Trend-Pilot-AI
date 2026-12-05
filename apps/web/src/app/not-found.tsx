import Link from 'next/link';
import { ROUTES } from '@/lib/constants/routes';

export default function NotFound() {
  return (
    <div className="min-h-screen flex items-center justify-center bg-light-surface dark:bg-dark-surface p-6">
      <div className="max-w-md w-full rounded border border-light-outline-variant bg-light-surface-container-lowest dark:border-dark-outline-variant dark:bg-dark-surface-container-lowest p-6 flex flex-col gap-4">
        <span className="font-mono text-mono-sm text-light-secondary dark:text-dark-secondary">
          404 · Not Found
        </span>
        <h1 className="font-headline text-headline-lg text-light-on-surface dark:text-dark-on-surface">
          Page not found
        </h1>
        <p className="font-body text-body-md text-light-on-surface-variant dark:text-dark-on-surface-variant">
          The requested TrendPilot route does not exist or has been moved.
        </p>
        <div>
          <Link
            href={ROUTES.overview}
            className="inline-flex items-center justify-center px-4 py-2 rounded-sm bg-light-primary text-light-on-primary dark:bg-dark-primary dark:text-dark-on-primary font-label text-label-lg hover:bg-light-primary-container dark:hover:bg-dark-primary-container"
          >
            Return to Overview
          </Link>
        </div>
      </div>
    </div>
  );
}
