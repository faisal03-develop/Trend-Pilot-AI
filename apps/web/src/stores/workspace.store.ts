import { create } from 'zustand';
import type { WorkspaceSummary } from '@trendpilot/contracts';
import { WORKSPACES } from '@/services/mock-data';
import { getStoredSession, setActiveWorkspace as persistActiveWorkspace } from '@/lib/api';

interface WorkspaceState {
  workspaces: WorkspaceSummary[];
  activeWorkspace: WorkspaceSummary;
  setActiveWorkspace: (workspaceId: string) => void;
}

const session = getStoredSession();
const sessionWorkspaces: WorkspaceSummary[] = session?.workspaces.map((workspace) => ({
  id: workspace.id,
  initials: workspace.name
    .split(/\s+/)
    .map((part) => part[0])
    .join('')
    .slice(0, 2)
    .toUpperCase(),
  name: workspace.name,
  roleLabel: workspace.role,
})) ?? WORKSPACES;

export const useWorkspaceStore = create<WorkspaceState>((set) => ({
  workspaces: sessionWorkspaces,
  activeWorkspace:
    sessionWorkspaces.find((workspace) => workspace.id === session?.activeWorkspaceId) ??
    sessionWorkspaces[0],
  setActiveWorkspace: (workspaceId) =>
    set((state) => {
      persistActiveWorkspace(workspaceId);
      return {
        activeWorkspace:
          state.workspaces.find((w) => w.id === workspaceId) ?? state.activeWorkspace,
      };
    }),
}));
