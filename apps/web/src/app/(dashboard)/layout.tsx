import type { ReactNode } from 'react';
import { AppShell } from '@/components/layout/app-shell';

// Dashboard pages render authenticated, request-specific data. They must never
// be prerendered at build time when the backend is unreachable.
export const dynamic = 'force-dynamic';

export default function DashboardLayout({ children }: { children: ReactNode }) {
  return <AppShell>{children}</AppShell>;
}
