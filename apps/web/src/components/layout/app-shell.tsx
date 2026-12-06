'use client';

import type { ReactNode } from 'react';
import { Sidebar } from '@/components/navigation/sidebar';
import { Topbar } from '@/components/navigation/topbar';
import { CommandPalette } from '@/components/modals/command-palette';
import { useUiStore } from '@/stores/ui.store';
import { useEffect, useState } from 'react';
import { useRouter } from 'next/navigation';
import { ROUTES } from '@/lib/constants/routes';
import { getStoredSession } from '@/lib/api';

export function AppShell({ children }: { children: ReactNode }) {
  const router = useRouter();
  const [ready, setReady] = useState(false);
  const mobileDrawerOpen = useUiStore((s) => s.mobileDrawerOpen);
  const setMobileDrawerOpen = useUiStore((s) => s.setMobileDrawerOpen);

  useEffect(() => {
    if (!getStoredSession()) {
      router.replace(ROUTES.login);
      return;
    }
    setReady(true);
  }, [router]);
  if (!ready) return null;

  return (
    <div className="min-h-screen flex bg-light-surface text-light-on-surface dark:bg-dark-surface dark:text-dark-on-surface">
      {/* Mobile Backdrop */}
      {mobileDrawerOpen ? (
        <div
          onClick={() => setMobileDrawerOpen(false)}
          className="fixed inset-0 z-30 bg-light-on-surface/40 lg:hidden"
        />
      ) : null}

      <Sidebar />

      <div className="flex-1 flex flex-col min-w-0">
        <Topbar />
        <main className="flex-1 p-4 sm:p-6 lg:p-8 max-w-[1440px] w-full mx-auto flex flex-col gap-gutter-lg">
          {children}
        </main>
      </div>

      <CommandPalette />
    </div>
  );
}
