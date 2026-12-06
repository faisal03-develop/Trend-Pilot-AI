import { siteConfig } from '@/config/site';
import type { UserProfile, WorkspaceSummary } from '@trendpilot/contracts';
import { getStoredSession } from '@/lib/api';

export interface ClientSession {
  user: UserProfile;
  workspace: WorkspaceSummary;
  authenticated: boolean;
}

export function getDefaultSession(): ClientSession {
  const session = getStoredSession();
  if (session) {
    const workspace =
      session.workspaces.find((item) => item.id === session.activeWorkspaceId) ?? session.workspaces[0];
    return {
      user: {
        id: session.user.id,
        name: session.user.full_name,
        title: 'TrendPilot Workspace Member',
        email: session.user.email,
        avatarUrl: '/images/avatar_alex.jpg',
      },
      workspace: workspace
        ? {
            id: workspace.id,
            initials: workspace.name
              .split(/\s+/)
              .map((part) => part[0])
              .join('')
              .slice(0, 2)
              .toUpperCase(),
            name: workspace.name,
            roleLabel: workspace.role,
          }
        : { ...siteConfig.defaultWorkspace },
      authenticated: true,
    };
  }
  return {
    user: { ...siteConfig.defaultUser },
    workspace: { ...siteConfig.defaultWorkspace },
    authenticated: false,
  };
}
