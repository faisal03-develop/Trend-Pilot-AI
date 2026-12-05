'use client';

import { useState, type FormEvent } from 'react';
import Link from 'next/link';
import { Button } from '@/components/ui/button';
import { Input } from '@/components/ui/input';
import { FormField } from '@/components/forms/form-field';
import { ROUTES } from '@/lib/constants/routes';
import { forgotPasswordSchema } from '@/lib/validation/auth';
import { forgotPassword } from '@/lib/auth';

export default function ForgotPasswordPage() {
  const [email, setEmail] = useState('');
  const [sent, setSent] = useState(false);
  const [submitting, setSubmitting] = useState(false);
  const [error, setError] = useState<string | null>(null);

  async function handleSubmit(e: FormEvent) {
    e.preventDefault();
    if (forgotPasswordSchema.safeParse({ email }).success) {
      setSubmitting(true);
      setError(null);
      try {
        await forgotPassword(email);
        setSent(true);
      } catch {
        setError('Unable to send reset instructions');
      } finally {
        setSubmitting(false);
      }
    }
  }

  return (
    <form onSubmit={handleSubmit} className="flex flex-col gap-4">
      <div className="flex flex-col gap-1">
        <h1 className="font-headline text-headline-md text-light-on-surface dark:text-dark-on-surface">
          Reset password
        </h1>
        <p className="font-body text-body-sm text-light-on-surface-variant dark:text-dark-on-surface-variant">
          Enter your work email and we will send a password reset link.
        </p>
      </div>
      <FormField id="fp-email" label="Work Email">
        <Input id="fp-email" type="email" value={email} onChange={(e) => setEmail(e.target.value)} required />
      </FormField>
      {sent ? (
        <p className="font-label text-label-sm text-light-success-text dark:text-dark-success-text">
          Reset instructions sent if an account exists for {email}.
        </p>
      ) : null}
      {error ? <p className="font-label text-label-sm text-light-error">{error}</p> : null}
      <Button type="submit" className="w-full" disabled={submitting}>
        {submitting ? 'Sending...' : 'Send Reset Link'}
      </Button>
      <Link
        href={ROUTES.login}
        className="text-center font-label text-label-md text-light-secondary dark:text-dark-secondary hover:underline"
      >
        Back to sign in
      </Link>
    </form>
  );
}
