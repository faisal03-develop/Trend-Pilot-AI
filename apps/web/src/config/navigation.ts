import { ROUTES } from '@/lib/constants/routes';

export type NavIconName =
  | 'layout-dashboard'
  | 'trending-up'
  | 'pen-tool'
  | 'check-circle-2'
  | 'calendar'
  | 'send'
  | 'bar-chart-3'
  | 'link-2'
  | 'database'
  | 'sliders-horizontal'
  | 'settings'
  | 'help-circle';

export interface NavItem {
  label: string;
  href: string;
  icon: NavIconName;
  badgeKey?: 'approvals';
  matchPrefixes?: string[];
}

export interface NavGroup {
  label: string;
  items: NavItem[];
}

export const SIDEBAR_NAV_GROUPS: NavGroup[] = [
  {
    label: 'Workspace',
    items: [
      {
        label: 'Overview',
        href: ROUTES.overview,
        icon: 'layout-dashboard',
      },
      {
        label: 'Explore Trends',
        href: ROUTES.trends,
        icon: 'trending-up',
        matchPrefixes: ['/trends'],
      },
      {
        label: 'Content Studio',
        href: ROUTES.contentStudio,
        icon: 'pen-tool',
        matchPrefixes: ['/content-studio'],
      },
      {
        label: 'Approval Queue',
        href: ROUTES.approvals,
        icon: 'check-circle-2',
        badgeKey: 'approvals',
      },
      {
        label: 'Content Calendar',
        href: ROUTES.calendar,
        icon: 'calendar',
      },
      {
        label: 'Published Posts',
        href: ROUTES.published,
        icon: 'send',
        matchPrefixes: ['/published'],
      },
      {
        label: 'Analytics',
        href: ROUTES.analytics,
        icon: 'bar-chart-3',
        matchPrefixes: ['/analytics'],
      },
    ],
  },
  {
    label: 'Management',
    items: [
      {
        label: 'Connected Accounts',
        href: ROUTES.settingsSocialAccounts,
        icon: 'link-2',
      },
      {
        label: 'Data Sources',
        href: ROUTES.settingsDataSources,
        icon: 'database',
      },
      {
        label: 'AI Preferences',
        href: ROUTES.settingsAiPreferences,
        icon: 'sliders-horizontal',
      },
    ],
  },
  {
    label: 'General',
    items: [
      {
        label: 'Settings',
        href: ROUTES.settings,
        icon: 'settings',
        matchPrefixes: ['/settings/profile', '/settings/workspace', '/settings/security', '/settings/billing', '/settings/notifications', '/settings/team'],
      },
      {
        label: 'Help & Docs',
        href: ROUTES.settingsWorkspace,
        icon: 'help-circle',
      },
    ],
  },
];

export const ROUTE_BREADCRUMB_MAP: { prefix: string; group: string; label: string }[] = [
  { prefix: '/overview', group: 'Workspace', label: 'Overview' },
  { prefix: '/trends', group: 'Workspace', label: 'Explore Trends' },
  { prefix: '/content-studio', group: 'Workspace', label: 'Content Studio' },
  { prefix: '/approvals', group: 'Workspace', label: 'Approval Queue' },
  { prefix: '/calendar', group: 'Workspace', label: 'Content Calendar' },
  { prefix: '/published', group: 'Workspace', label: 'Published Posts' },
  { prefix: '/analytics/content', group: 'Analytics', label: 'Content Performance' },
  { prefix: '/analytics/performance', group: 'Analytics', label: 'Performance Benchmarks' },
  { prefix: '/analytics', group: 'Workspace', label: 'Analytics' },
  { prefix: '/settings/integrations/social-accounts', group: 'Management', label: 'Connected Accounts' },
  { prefix: '/settings/integrations/data-sources', group: 'Management', label: 'Data Sources' },
  { prefix: '/settings/ai-preferences', group: 'Management', label: 'AI Preferences' },
  { prefix: '/settings/profile', group: 'Settings', label: 'Profile' },
  { prefix: '/settings/workspace', group: 'Settings', label: 'Workspace' },
  { prefix: '/settings/notifications', group: 'Settings', label: 'Notifications' },
  { prefix: '/settings/security', group: 'Settings', label: 'Security' },
  { prefix: '/settings/billing', group: 'Settings', label: 'Billing' },
  { prefix: '/settings/team/members', group: 'Settings', label: 'Team Members' },
  { prefix: '/settings/team/roles', group: 'Settings', label: 'Roles & Permissions' },
  { prefix: '/settings', group: 'General', label: 'Settings' },
];
