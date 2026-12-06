'use client';

import Link from 'next/link';
import { usePathname } from 'next/navigation';
import { ROUTES } from '@/lib/constants/routes';
import { cn } from '@/lib/utils';

const SETTINGS_LINKS = [
  { label: 'Profile', href: ROUTES.settingsProfile },
  { label: 'Workspace', href: ROUTES.settingsWorkspace },
  { label: 'AI Preferences', href: ROUTES.settingsAiPreferences },
  { label: 'Social Accounts', href: ROUTES.settingsSocialAccounts },
  { label: 'Data Sources', href: ROUTES.settingsDataSources },
  { label: 'Notifications', href: ROUTES.settingsNotifications },
  { label: 'Security', href: ROUTES.settingsSecurity },
  { label: 'Team Members', href: ROUTES.settingsTeamMembers },
  { label: 'Roles', href: ROUTES.settingsTeamRoles },
  { label: 'Billing', href: ROUTES.settingsBilling },
];

export function SettingsNav() {
  const pathname = usePathname();

  return (
    <nav
      aria-label="Settings sections"
      className="flex flex-wrap gap-1.5 pb-4 border-b border-light-outline-variant dark:border-dark-outline-variant"
    >
      {SETTINGS_LINKS.map((item) => {
        const active = pathname === item.href;
        return (
          <Link
            key={item.href}
            href={item.href}
            className={cn(
              'px-3 py-1.5 rounded-sm font-label text-label-md transition-colors duration-state-change',
              active
                ? 'bg-light-secondary-container text-light-on-secondary-container dark:bg-dark-secondary-container dark:text-dark-on-secondary-container'
                : 'text-light-on-surface-variant dark:text-dark-on-surface-variant hover:bg-light-surface-container-low dark:hover:bg-dark-surface-container-low',
            )}
          >
            {item.label}
          </Link>
        );
      })}
    </nav>
  );
}
