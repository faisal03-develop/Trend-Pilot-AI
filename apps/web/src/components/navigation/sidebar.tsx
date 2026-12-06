'use client';

import { useState } from 'react';
import Link from 'next/link';
import { usePathname } from 'next/navigation';
import {
  BarChart3,
  Calendar,
  CheckCircle2,
  ChevronsUpDown,
  Database,
  HelpCircle,
  LayoutDashboard,
  Link2,
  MoreVertical,
  PanelLeftClose,
  PanelLeftOpen,
  PenTool,
  Send,
  Settings,
  SlidersHorizontal,
  TrendingUp,
  X,
} from 'lucide-react';
import { SIDEBAR_NAV_GROUPS, type NavIconName } from '@/config/navigation';
import { siteConfig } from '@/config/site';
import { ROUTES } from '@/lib/constants/routes';
import { cn } from '@/lib/utils';
import { useUiStore } from '@/stores/ui.store';
import { useWorkspaceStore } from '@/stores/workspace.store';
import { useContentStore } from '@/stores/content.store';

const ICON_MAP: Record<NavIconName, typeof LayoutDashboard> = {
  'layout-dashboard': LayoutDashboard,
  'trending-up': TrendingUp,
  'pen-tool': PenTool,
  'check-circle-2': CheckCircle2,
  calendar: Calendar,
  send: Send,
  'bar-chart-3': BarChart3,
  'link-2': Link2,
  database: Database,
  'sliders-horizontal': SlidersHorizontal,
  settings: Settings,
  'help-circle': HelpCircle,
};

export function Sidebar() {
  const pathname = usePathname();
  const sidebarCollapsed = useUiStore((s) => s.sidebarCollapsed);
  const mobileDrawerOpen = useUiStore((s) => s.mobileDrawerOpen);
  const toggleSidebar = useUiStore((s) => s.toggleSidebar);
  const setMobileDrawerOpen = useUiStore((s) => s.setMobileDrawerOpen);

  const workspaces = useWorkspaceStore((s) => s.workspaces);
  const activeWorkspace = useWorkspaceStore((s) => s.activeWorkspace);
  const setActiveWorkspace = useWorkspaceStore((s) => s.setActiveWorkspace);
  const [wsOpen, setWsOpen] = useState(false);

  const drafts = useContentStore((s) => s.drafts);
  const awaitingCount = drafts.filter((d) => d.status === 'awaiting_approval').length;

  function isRouteActive(href: string, matchPrefixes?: string[]): boolean {
    if (pathname === href) return true;
    if (matchPrefixes?.some((prefix) => pathname.startsWith(prefix))) return true;
    return false;
  }

  return (
    <aside
      id="app-sidebar"
      data-collapsed={sidebarCollapsed ? 'true' : 'false'}
      className={cn(
        'fixed inset-y-0 left-0 z-40 w-60 lg:static min-h-screen flex flex-col justify-between border-r border-light-outline-variant bg-light-surface-container-lowest dark:border-dark-outline-variant dark:bg-dark-surface-container-lowest lg:translate-x-0 transition-transform duration-surface-enter shrink-0',
        sidebarCollapsed ? 'lg:w-16' : 'lg:w-60',
        mobileDrawerOpen ? 'translate-x-0' : '-translate-x-full',
      )}
    >
      <div className="flex flex-col">
        {/* Brand & Collapse */}
        <div className="h-14 px-4 flex items-center justify-between border-b border-light-outline-variant dark:border-dark-outline-variant">
          <Link
            href={ROUTES.overview}
            onClick={() => setMobileDrawerOpen(false)}
            className="flex items-center gap-2.5 min-w-0"
          >
            <svg
              width="24"
              height="24"
              viewBox="0 0 24 24"
              fill="none"
              aria-hidden="true"
              className="shrink-0 text-light-primary dark:text-dark-primary"
            >
              <rect
                x="2"
                y="2"
                width="20"
                height="20"
                rx="5"
                stroke="currentColor"
                strokeWidth="1.75"
              />
              <path
                d="M7 15.5L11 11.5L13.5 14L17.5 8.5"
                stroke="#4648D4"
                strokeWidth="2"
                strokeLinecap="round"
                strokeLinejoin="round"
              />
              <path
                d="M14.5 8.5H17.5V11.5"
                stroke="#4648D4"
                strokeWidth="2"
                strokeLinecap="round"
                strokeLinejoin="round"
              />
            </svg>
            <span
              className={cn(
                'sidebar-label font-headline text-headline-sm text-light-on-surface dark:text-dark-on-surface truncate',
                sidebarCollapsed && 'lg:hidden',
              )}
            >
              TrendPilot AI
            </span>
          </Link>

          <button
            type="button"
            onClick={toggleSidebar}
            aria-label={sidebarCollapsed ? 'Expand sidebar' : 'Collapse sidebar'}
            className="hidden lg:inline-flex items-center justify-center w-7 h-7 rounded-xs text-light-on-surface-variant dark:text-dark-on-surface-variant hover:bg-light-surface-container-low dark:hover:bg-dark-surface-container-low"
          >
            {sidebarCollapsed ? (
              <PanelLeftOpen className="w-4 h-4" aria-hidden="true" />
            ) : (
              <PanelLeftClose className="w-4 h-4" aria-hidden="true" />
            )}
          </button>

          <button
            type="button"
            onClick={() => setMobileDrawerOpen(false)}
            aria-label="Close navigation"
            className="lg:hidden inline-flex items-center justify-center w-7 h-7 rounded-xs text-light-on-surface-variant dark:text-dark-on-surface-variant"
          >
            <X className="w-4 h-4" aria-hidden="true" />
          </button>
        </div>

        {/* Workspace Selector */}
        <div className="relative p-3 border-b border-light-outline-variant dark:border-dark-outline-variant">
          <button
            type="button"
            onClick={() => setWsOpen((v) => !v)}
            aria-expanded={wsOpen}
            className="w-full flex items-center justify-between gap-2 px-2.5 py-2 rounded-sm border border-light-outline-variant bg-light-surface-container-low dark:border-dark-outline-variant dark:bg-dark-surface-container-low hover:border-light-outline dark:hover:border-dark-outline transition-colors duration-state-change"
          >
            <div className="flex items-center gap-2 min-w-0">
              <span className="w-5 h-5 rounded-xs bg-light-primary text-light-on-primary dark:bg-dark-primary dark:text-dark-on-primary flex items-center justify-center shrink-0">
                <span className="font-label text-label-sm">{activeWorkspace.initials}</span>
              </span>
              <span
                className={cn(
                  'sidebar-label font-label text-label-lg text-light-on-surface dark:text-dark-on-surface truncate',
                  sidebarCollapsed && 'lg:hidden',
                )}
              >
                {activeWorkspace.name}
              </span>
            </div>
            <ChevronsUpDown
              className={cn(
                'sidebar-label w-3.5 h-3.5 text-light-outline dark:text-dark-outline shrink-0',
                sidebarCollapsed && 'lg:hidden',
              )}
              aria-hidden="true"
            />
          </button>

          {wsOpen ? (
            <div className="absolute left-3 right-3 top-full mt-1 z-30 rounded border border-light-outline-variant bg-light-surface-container-lowest dark:border-dark-outline-variant dark:bg-dark-surface-container-lowest shadow-sm p-1">
              {workspaces.map((ws) => (
                <button
                  key={ws.id}
                  type="button"
                  onClick={() => {
                    setActiveWorkspace(ws.id);
                    setWsOpen(false);
                  }}
                  className={cn(
                    'w-full flex items-center gap-2 px-2 py-1.5 rounded-xs text-left font-label text-label-md transition-colors duration-state-change',
                    ws.id === activeWorkspace.id
                      ? 'bg-light-secondary-container text-light-on-secondary-container dark:bg-dark-secondary-container dark:text-dark-on-secondary-container'
                      : 'text-light-on-surface dark:text-dark-on-surface hover:bg-light-surface-container-low dark:hover:bg-dark-surface-container-low',
                  )}
                >
                  <span className="w-5 h-5 rounded-xs bg-light-primary text-light-on-primary dark:bg-dark-primary dark:text-dark-on-primary flex items-center justify-center shrink-0 text-label-sm">
                    {ws.initials}
                  </span>
                  <span className="truncate">{ws.name}</span>
                </button>
              ))}
            </div>
          ) : null}
        </div>

        {/* Navigation Groups */}
        <nav aria-label="Primary navigation" className="p-3 flex flex-col gap-5">
          {SIDEBAR_NAV_GROUPS.map((group) => (
            <div key={group.label} className="flex flex-col gap-1">
              <span
                className={cn(
                  'sidebar-label px-2.5 pb-1 font-label text-label-sm uppercase tracking-wider text-light-outline dark:text-dark-outline',
                  sidebarCollapsed && 'lg:hidden',
                )}
              >
                {group.label}
              </span>
              {group.items.map((item) => {
                const Icon = ICON_MAP[item.icon];
                const active = isRouteActive(item.href, item.matchPrefixes);
                return (
                  <Link
                    key={item.label}
                    href={item.href}
                    onClick={() => setMobileDrawerOpen(false)}
                    aria-current={active ? 'page' : undefined}
                    title={sidebarCollapsed ? item.label : undefined}
                    className={cn(
                      'flex items-center justify-between gap-2 px-2.5 py-2 rounded-sm transition-colors duration-state-change',
                      active
                        ? 'bg-light-secondary-container text-light-on-secondary-container dark:bg-dark-secondary-container dark:text-dark-on-secondary-container'
                        : 'text-light-on-surface-variant dark:text-dark-on-surface-variant hover:bg-light-surface-container-low hover:text-light-on-surface dark:hover:bg-dark-surface-container-low dark:hover:text-dark-on-surface',
                    )}
                  >
                    <span className="flex items-center gap-2.5 min-w-0">
                      <Icon className="w-4 h-4 shrink-0" aria-hidden="true" />
                      <span
                        className={cn(
                          'sidebar-label font-label text-label-lg truncate',
                          sidebarCollapsed && 'lg:hidden',
                        )}
                      >
                        {item.label}
                      </span>
                    </span>
                    {item.badgeKey === 'approvals' ? (
                      <span
                        role="status"
                        className={cn(
                          'sidebar-label inline-flex items-center justify-center min-w-[20px] h-5 px-1.5 rounded-xs bg-light-secondary-container text-light-on-secondary-container dark:bg-dark-secondary-container dark:text-dark-on-secondary-container tabular-nums font-label text-label-sm',
                          sidebarCollapsed && 'lg:hidden',
                        )}
                      >
                        {awaitingCount}
                      </span>
                    ) : null}
                  </Link>
                );
              })}
            </div>
          ))}
        </nav>
      </div>

      {/* User Profile Footer */}
      <div className="p-3 border-t border-light-outline-variant dark:border-dark-outline-variant">
        <Link
          href={ROUTES.settingsProfile}
          onClick={() => setMobileDrawerOpen(false)}
          className="w-full flex items-center justify-between gap-2 p-2 rounded-sm hover:bg-light-surface-container-low dark:hover:bg-dark-surface-container-low transition-colors duration-state-change"
        >
          <div className="flex items-center gap-2.5 min-w-0">
            <img
              src={siteConfig.defaultUser.avatarUrl}
              alt={siteConfig.defaultUser.name}
              className="w-8 h-8 rounded-full object-cover border border-light-outline-variant dark:border-dark-outline-variant shrink-0"
            />
            <div
              className={cn(
                'sidebar-label flex flex-col items-start min-w-0',
                sidebarCollapsed && 'lg:hidden',
              )}
            >
              <span className="font-label text-label-lg text-light-on-surface dark:text-dark-on-surface truncate">
                {siteConfig.defaultUser.name}
              </span>
              <span className="font-label text-label-sm text-light-outline dark:text-dark-outline truncate">
                {siteConfig.defaultUser.title}
              </span>
            </div>
          </div>
          <MoreVertical
            className={cn(
              'sidebar-label w-4 h-4 text-light-outline dark:text-dark-outline shrink-0',
              sidebarCollapsed && 'lg:hidden',
            )}
            aria-hidden="true"
          />
        </Link>
      </div>
    </aside>
  );
}
