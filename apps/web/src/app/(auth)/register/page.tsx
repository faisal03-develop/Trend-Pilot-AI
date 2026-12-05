'use client';

import { useState, type FormEvent } from 'react';
import Link from 'next/link';
import { useRouter } from 'next/navigation';
import { Button } from '@/components/ui/button';
import { Input } from '@/components/ui/input';
import { FormField } from '@/components/forms/form-field';
import { ROUTES } from '@/lib/constants/routes';
import { registerSchema } from '@/lib/validation/auth';
import { register } from '@/lib/auth';
import { ApiError } from '@/lib/api';

export default function RegisterPage() {
  const router = useRouter();
  const [name, setName] = useState('');
  const [email, setEmail] = useState('');
  const [workspaceName, setWorkspaceName] = useState('');
  const [password, setPassword] = useState('');
  const [error, setError] = useState<string | null>(null);
  const [submitting, setSubmitting] = useState(false);

  async function handleSubmit(e: FormEvent) {
    e.preventDefault();
    const parsed = registerSchema.safeParse({ name, email, workspaceName, password });
    if (!parsed.success) {
      setError(parsed.error.issues[0]?.message ?? 'Check form fields');
      return;
    }
    setSubmitting(true);
    try {
      await register({
        email: parsed.data.email,
        password: parsed.data.password,
        full_name: parsed.data.name,
        workspace_name: parsed.data.workspaceName,
      });
      router.push(ROUTES.verifyEmail);
    } catch (err) {
      setError(err instanceof ApiError ? err.message : 'Unable to create workspace');
    } finally {
      setSubmitting(false);
    }
  }

  return (
    <form onSubmit={handleSubmit} className="flex flex-col gap-4">
      <div className="flex flex-col gap-1">
        <h1 className="font-headline text-headline-md text-light-on-surface dark:text-dark-on-surface">
          Create your workspace
        </h1>
        <p className="font-body text-body-sm text-light-on-surface-variant dark:text-dark-on-surface-variant">
          Start tracking high-velocity engineering trends.
        </p>
      </div>
      <FormField id="reg-name" label="Full Name">
        <Input id="reg-name" value={name} onChange={(e) => setName(e.target.value)} required />
      </FormField>
      <FormField id="reg-email" label="Work Email">
        <Input id="reg-email" type="email" value={email} onChange={(e) => setEmail(e.target.value)} required />
      </FormField>
      <FormField id="reg-ws" label="Workspace Name">
        <Input id="reg-ws" value={workspaceName} onChange={(e) => setWorkspaceName(e.target.value)} required />
      </FormField>
      <FormField id="reg-pw" label="Password">
        <Input id="reg-pw" type="password" value={password} onChange={(e) => setPassword(e.target.value)} required />
      </FormField>
      {error ? (
        <p className="font-label text-label-sm text-light-error dark:text-dark-error">{error}</p>
      ) : null}
      <Button type="submit" className="w-full" disabled={submitting}>
        {submitting ? 'Creating workspace...' : 'Create Workspace'}
      </Button>
      <Link
        href={ROUTES.login}
        className="text-center font-label text-label-md text-light-secondary dark:text-dark-secondary hover:underline"
      >
        Already have an account? Sign in
      </Link>
    </form>
  );
}
