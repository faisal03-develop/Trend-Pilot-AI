import type { ReactNode } from 'react';
import Link from 'next/link';
import { ROUTES } from '@/lib/constants/routes';

export default function AuthLayout({ children }: { children: ReactNode }) {
  return (
    <div className="min-h-screen flex flex-col items-center justify-center p-4 sm:p-6 bg-light-surface dark:bg-dark-surface">
      <div className="w-full max-w-md flex flex-col gap-6">
        <Link href={ROUTES.overview} className="inline-flex items-center gap-2.5 self-center">
          <svg
            width="28"
            height="28"
            viewBox="0 0 24 24"
            fill="none"
            aria-hidden="true"
            className="text-light-primary dark:text-dark-primary"
          >
            <rect
              x="2"
              y="2"
              width="20"
              height="20"
              rx="5"
              stroke="currentColor"
              strokeWidth="1.75"
            />
            <path
              d="M7 15.5L11 11.5L13.5 14L17.5 8.5"
              stroke="#4648D4"
              strokeWidth="2"
              strokeLinecap="round"
              strokeLinejoin="round"
            />
            <path
              d="M14.5 8.5H17.5V11.5"
              stroke="#4648D4"
              strokeWidth="2"
              strokeLinecap="round"
              strokeLinejoin="round"
            />
          </svg>
          <span className="font-headline text-headline-md text-light-on-surface dark:text-dark-on-surface">
            TrendPilot AI
          </span>
        </Link>
        <div className="rounded border border-light-outline-variant bg-light-surface-container-lowest dark:border-dark-outline-variant dark:bg-dark-surface-container-lowest p-6">
          {children}
        </div>
      </div>
    </div>
  );
}
