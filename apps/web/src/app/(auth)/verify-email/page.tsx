'use client';

import Link from 'next/link';
import { ROUTES } from '@/lib/constants/routes';
import { verifyEmail } from '@/lib/auth';
import { useState } from 'react';
import { Button } from '@/components/ui/button';

export default function VerifyEmailPage() {
  const token = typeof window === 'undefined' ? null : new URLSearchParams(window.location.search).get('token');
  const [status, setStatus] = useState<'idle' | 'verifying' | 'verified' | 'error'>('idle');
  async function handleVerify() {
    const tokenValue = new URLSearchParams(window.location.search).get('token');
    if (!tokenValue) return;
    setStatus('verifying');
    try {
      await verifyEmail(tokenValue);
      setStatus('verified');
    } catch {
      setStatus('error');
    }
  }
  return (
    <div className="flex flex-col gap-4">
      <h1 className="font-headline text-headline-md text-light-on-surface dark:text-dark-on-surface">
        Verify your email
      </h1>
      <p className="font-body text-body-sm text-light-on-surface-variant dark:text-dark-on-surface-variant">
        Check your inbox for the verification link to activate your TrendPilot AI workspace.
      </p>
      {token ? (
        <Button type="button" onClick={handleVerify} disabled={status === 'verifying'}>
          {status === 'verifying' ? 'Verifying...' : status === 'verified' ? 'Email verified' : 'Verify email'}
        </Button>
      ) : null}
      {status === 'error' ? <p className="font-label text-label-sm text-light-error">Verification failed or the link expired.</p> : null}
      <Link
        href={ROUTES.overview}
        className="w-full inline-flex items-center justify-center px-4 py-2 rounded-sm bg-light-primary text-light-on-primary dark:bg-dark-primary dark:text-dark-on-primary font-label text-label-lg"
      >
        Continue to Overview
      </Link>
    </div>
  );
}
