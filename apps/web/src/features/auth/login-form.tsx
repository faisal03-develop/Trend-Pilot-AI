'use client';

import { useState, type FormEvent } from 'react';
import Link from 'next/link';
import { useRouter } from 'next/navigation';
import { Button } from '@/components/ui/button';
import { Input } from '@/components/ui/input';
import { FormField } from '@/components/forms/form-field';
import { ROUTES } from '@/lib/constants/routes';
import { loginSchema } from '@/lib/validation/auth';
import { login } from '@/lib/auth';
import { ApiError } from '@/lib/api';

export function LoginForm() {
  const router = useRouter();
  const [email, setEmail] = useState('');
  const [password, setPassword] = useState('');
  const [error, setError] = useState<string | null>(null);
  const [submitting, setSubmitting] = useState(false);

  async function handleSubmit(e: FormEvent) {
    e.preventDefault();
    const parsed = loginSchema.safeParse({ email, password });
    if (!parsed.success) {
      setError(parsed.error.issues[0]?.message ?? 'Invalid credentials');
      return;
    }
    setError(null);
    setSubmitting(true);
    try {
      await login(parsed.data.email, parsed.data.password);
      router.push(ROUTES.overview);
    } catch (err) {
      setError(err instanceof ApiError ? err.message : 'Unable to sign in');
    } finally {
      setSubmitting(false);
    }
  }

  return (
    <form onSubmit={handleSubmit} className="flex flex-col gap-4">
      <div className="flex flex-col gap-1">
        <h1 className="font-headline text-headline-md text-light-on-surface dark:text-dark-on-surface">
          Sign in to TrendPilot AI
        </h1>
        <p className="font-body text-body-sm text-light-on-surface-variant dark:text-dark-on-surface-variant">
          Access your trend intelligence and approval workspace.
        </p>
      </div>

      <FormField id="login-email" label="Work Email">
        <Input
          id="login-email"
          type="email"
          value={email}
          onChange={(e) => setEmail(e.target.value)}
          required
        />
      </FormField>

      <FormField id="login-password" label="Password">
        <Input
          id="login-password"
          type="password"
          value={password}
          onChange={(e) => setPassword(e.target.value)}
          required
        />
      </FormField>

      {error ? (
        <p className="font-label text-label-sm text-light-error dark:text-dark-error">{error}</p>
      ) : null}

      <div className="flex items-center justify-between text-label-md">
        <Link
          href={ROUTES.forgotPassword}
          className="font-label text-label-md text-light-secondary dark:text-dark-secondary hover:underline"
        >
          Forgot password?
        </Link>
        <Link
          href={ROUTES.register}
          className="font-label text-label-md text-light-on-surface-variant dark:text-dark-on-surface-variant hover:underline"
        >
          Create workspace
        </Link>
      </div>

      <Button type="submit" className="w-full" disabled={submitting}>
        {submitting ? 'Signing in...' : 'Sign In'}
      </Button>
    </form>
  );
}
