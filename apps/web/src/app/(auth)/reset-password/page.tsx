'use client';

import { useState, type FormEvent } from 'react';
import { useRouter } from 'next/navigation';
import { Button } from '@/components/ui/button';
import { Input } from '@/components/ui/input';
import { FormField } from '@/components/forms/form-field';
import { ROUTES } from '@/lib/constants/routes';
import { resetPasswordSchema } from '@/lib/validation/auth';
import { resetPassword } from '@/lib/auth';

export default function ResetPasswordPage() {
  const router = useRouter();
  const [password, setPassword] = useState('');
  const [confirmPassword, setConfirmPassword] = useState('');
  const [error, setError] = useState<string | null>(null);
  const [submitting, setSubmitting] = useState(false);

  async function handleSubmit(e: FormEvent) {
    e.preventDefault();
    const parsed = resetPasswordSchema.safeParse({ password, confirmPassword });
    if (!parsed.success) {
      setError(parsed.error.issues[0]?.message ?? 'Invalid password');
      return;
    }
    const token = new URLSearchParams(window.location.search).get('token');
    if (!token) {
      setError('Reset token is missing');
      return;
    }
    setSubmitting(true);
    try {
      await resetPassword(token, parsed.data.password);
      router.push(ROUTES.login);
    } catch (err) {
      setError(err instanceof Error ? err.message : 'Unable to reset password');
    } finally {
      setSubmitting(false);
    }
  }

  return (
    <form onSubmit={handleSubmit} className="flex flex-col gap-4">
      <h1 className="font-headline text-headline-md text-light-on-surface dark:text-dark-on-surface">
        Set a new password
      </h1>
      <FormField id="rp-pw" label="New Password">
        <Input id="rp-pw" type="password" value={password} onChange={(e) => setPassword(e.target.value)} required />
      </FormField>
      <FormField id="rp-confirm" label="Confirm Password">
        <Input
          id="rp-confirm"
          type="password"
          value={confirmPassword}
          onChange={(e) => setConfirmPassword(e.target.value)}
          required
        />
      </FormField>
      {error ? (
        <p className="font-label text-label-sm text-light-error dark:text-dark-error">{error}</p>
      ) : null}
      <Button type="submit" className="w-full" disabled={submitting}>
        {submitting ? 'Updating...' : 'Update Password'}
      </Button>
    </form>
  );
}
