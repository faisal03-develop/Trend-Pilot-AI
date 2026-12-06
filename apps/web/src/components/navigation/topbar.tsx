'use client';

import { useState } from 'react';
import Link from 'next/link';
import { usePathname, useRouter } from 'next/navigation';
import { Bell, ChevronRight, LogOut, Menu, Moon, Search, Sun } from 'lucide-react';
import { ROUTE_BREADCRUMB_MAP } from '@/config/navigation';
import { ROUTES } from '@/lib/constants/routes';
import { useTheme } from '@/hooks/use-theme';
import { useUiStore } from '@/stores/ui.store';
import { useCommandPaletteShortcut } from '@/hooks/use-command-palette';
import { getDefaultSession } from '@/lib/auth';
import { logout } from '@/lib/auth';

export function Topbar() {
  const pathname = usePathname();
  const router = useRouter();
  const session = getDefaultSession();
  const { toggleTheme } = useTheme();
  const toggleMobileDrawer = useUiStore((s) => s.toggleMobileDrawer);
  const setCommandPaletteOpen = useUiStore((s) => s.setCommandPaletteOpen);
  const [notifOpen, setNotifOpen] = useState(false);

  async function handleLogout() {
    await logout();
    router.replace(ROUTES.login);
  }

  useCommandPaletteShortcut();

  const breadcrumb =
    ROUTE_BREADCRUMB_MAP.find((b) => pathname.startsWith(b.prefix)) ?? {
      group: 'Workspace',
      label: 'Overview',
    };

  return (
    <header className="sticky top-0 z-20 h-14 px-4 lg:px-8 flex items-center justify-between gap-4 border-b border-light-outline-variant bg-light-surface-container-lowest dark:border-dark-outline-variant dark:bg-dark-surface-container-lowest">
      <div className="flex items-center gap-3 min-w-0">
        <button
          type="button"
          onClick={toggleMobileDrawer}
          aria-label="Open navigation"
          className="lg:hidden inline-flex items-center justify-center w-9 h-9 rounded-sm border border-light-outline-variant dark:border-dark-outline-variant text-light-on-surface dark:text-dark-on-surface"
        >
          <Menu className="w-4 h-4" aria-hidden="true" />
        </button>

        <nav aria-label="Breadcrumb" className="flex items-center gap-2 min-w-0">
          <span className="font-label text-label-md text-light-outline dark:text-dark-outline hidden sm:inline">
            {breadcrumb.group}
          </span>
          <ChevronRight
            className="w-3.5 h-3.5 text-light-outline dark:text-dark-outline hidden sm:inline"
            aria-hidden="true"
          />
          <span className="font-label text-label-lg text-light-on-surface dark:text-dark-on-surface truncate">
            {breadcrumb.label}
          </span>
        </nav>
      </div>

      <div className="flex items-center gap-2.5">
        {/* Global Search Trigger */}
        <button
          type="button"
          onClick={() => setCommandPaletteOpen(true)}
          aria-label="Search trends and drafts"
          className="relative hidden md:flex items-center w-64 lg:w-72 h-9 pl-9 pr-12 rounded-sm border border-light-outline-variant bg-light-surface text-light-outline dark:border-dark-outline-variant dark:bg-dark-surface dark:text-dark-outline font-body text-body-sm text-left hover:border-light-outline dark:hover:border-dark-outline focus:outline-none focus:ring-2 focus:ring-light-secondary dark:focus:ring-dark-secondary"
        >
          <Search
            className="w-4 h-4 text-light-outline dark:text-dark-outline absolute left-3 top-1/2 -translate-y-1/2 pointer-events-none"
            aria-hidden="true"
          />
          <span className="truncate">Search trends, drafts...</span>
          <span className="font-mono text-mono-sm text-light-outline dark:text-dark-outline absolute right-2.5 top-1/2 -translate-y-1/2 pointer-events-none">
            ⌘K
          </span>
        </button>

        {/* Notifications */}
        <div className="relative">
          <button
            type="button"
            onClick={() => setNotifOpen((v) => !v)}
            aria-label="Notifications"
            className="relative inline-flex items-center justify-center w-9 h-9 rounded-sm border border-light-outline-variant bg-light-surface-container-lowest text-light-on-surface-variant dark:border-dark-outline-variant dark:bg-dark-surface-container-lowest dark:text-dark-on-surface-variant hover:bg-light-surface-container-low hover:text-light-on-surface dark:hover:bg-dark-surface-container-low dark:hover:text-dark-on-surface transition-colors duration-state-change"
          >
            <Bell className="w-4 h-4" aria-hidden="true" />
            <span
              role="status"
              aria-label="Unread notifications"
              className="absolute top-2 right-2 w-2 h-2 rounded-full bg-light-secondary dark:bg-dark-secondary"
            />
          </button>

          {notifOpen ? (
            <div className="absolute right-0 top-full mt-2 w-80 rounded border border-light-outline-variant bg-light-surface-container-lowest dark:border-dark-outline-variant dark:bg-dark-surface-container-lowest shadow-md p-3 flex flex-col gap-2 z-30">
              <div className="flex items-center justify-between pb-2 border-b border-light-outline-variant dark:border-dark-outline-variant">
                <span className="font-label text-label-lg text-light-on-surface dark:text-dark-on-surface">
                  Notifications
                </span>
                <Link
                  href={ROUTES.settingsNotifications}
                  onClick={() => setNotifOpen(false)}
                  className="font-label text-label-sm text-light-secondary dark:text-dark-secondary hover:underline"
                >
                  Preferences
                </Link>
              </div>
              <Link
                href={ROUTES.approvals}
                onClick={() => setNotifOpen(false)}
                className="p-2 rounded-xs hover:bg-light-surface-container-low dark:hover:bg-dark-surface-container-low flex flex-col gap-0.5"
              >
                <span className="font-body text-body-sm text-light-on-surface dark:text-dark-on-surface">
                  4 drafts awaiting explicit sign-off
                </span>
                <span className="font-body text-body-sm text-light-outline dark:text-dark-outline">
                  Approval Queue · 42m ago
                </span>
              </Link>
              <Link
                href={ROUTES.trends}
                onClick={() => setNotifOpen(false)}
                className="p-2 rounded-xs hover:bg-light-surface-container-low dark:hover:bg-dark-surface-container-low flex flex-col gap-0.5"
              >
                <span className="font-body text-body-sm text-light-on-surface dark:text-dark-on-surface">
                  AI Coding Agents reached score 94/100
                </span>
                <span className="font-body text-body-sm text-light-outline dark:text-dark-outline">
                  24 sources · 14m ago
                </span>
              </Link>
            </div>
          ) : null}
        </div>

        {/* Theme Toggle */}
        <button
          type="button"
          onClick={toggleTheme}
          aria-label="Toggle theme"
          className="inline-flex items-center justify-center w-9 h-9 rounded-sm border border-light-outline-variant bg-light-surface-container-lowest text-light-on-surface-variant dark:border-dark-outline-variant dark:bg-dark-surface-container-lowest dark:text-dark-on-surface-variant hover:bg-light-surface-container-low hover:text-light-on-surface dark:hover:bg-dark-surface-container-low dark:hover:text-dark-on-surface transition-colors duration-state-change"
        >
          <Sun className="w-4 h-4 dark:hidden" aria-hidden="true" />
          <Moon className="w-4 h-4 hidden dark:block" aria-hidden="true" />
        </button>

        {/* User Avatar */}
        <Link
          href={ROUTES.settingsProfile}
          aria-label="Account menu"
          className="inline-flex items-center gap-2 rounded-full focus:outline-none focus:ring-2 focus:ring-light-secondary dark:focus:ring-dark-secondary"
        >
          <img
            src={session.user.avatarUrl}
            alt={session.user.name}
            className="w-8 h-8 rounded-full object-cover border border-light-outline-variant dark:border-dark-outline-variant"
          />
        </Link>
        <button
          type="button"
          onClick={handleLogout}
          aria-label="Sign out"
          className="inline-flex items-center justify-center w-9 h-9 rounded-sm border border-light-outline-variant bg-light-surface-container-lowest text-light-on-surface-variant dark:border-dark-outline-variant dark:bg-dark-surface-container-lowest dark:text-dark-on-surface-variant hover:text-light-error dark:hover:text-dark-error"
        >
          <LogOut className="w-4 h-4" aria-hidden="true" />
        </button>
      </div>
    </header>
  );
}
