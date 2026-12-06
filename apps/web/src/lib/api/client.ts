import { env } from '@/config/env';

export class ApiError extends Error {
  constructor(
    public readonly status: number,
    message: string,
    public readonly code?: string,
    public readonly details?: unknown,
  ) {
    super(message);
    this.name = 'ApiError';
  }
}

export interface AuthSession {
  accessToken: string;
  refreshToken: string;
  expiresIn: number;
  user: {
    id: string;
    email: string;
    full_name: string;
    is_verified: boolean;
  };
  workspaces: Array<{
    id: string;
    name: string;
    slug: string;
    role: string;
  }>;
  activeWorkspaceId?: string;
}

const SESSION_KEY = 'trendpilot.auth';

export function getStoredSession(): AuthSession | null {
  if (typeof window === 'undefined') return null;
  try {
    const value = window.localStorage.getItem(SESSION_KEY);
    return value ? (JSON.parse(value) as AuthSession) : null;
  } catch {
    return null;
  }
}

export function storeSession(session: AuthSession): void {
  if (typeof window === 'undefined') return;
  window.localStorage.setItem(SESSION_KEY, JSON.stringify(session));
}

export function clearSession(): void {
  if (typeof window === 'undefined') return;
  window.localStorage.removeItem(SESSION_KEY);
}

export function setActiveWorkspace(workspaceId: string): AuthSession | null {
  const session = getStoredSession();
  if (!session) return null;
  const updated = { ...session, activeWorkspaceId: workspaceId };
  storeSession(updated);
  return updated;
}

export async function apiRequest<T>(
  path: string,
  init?: RequestInit,
): Promise<T> {
  const url = path.startsWith('http') ? path : `${env.apiUrl}${path}`;
  const session = getStoredSession();
  const headers = new Headers(init?.headers);
  headers.set('Content-Type', headers.get('Content-Type') ?? 'application/json');
  if (session?.accessToken) {
    headers.set('Authorization', `Bearer ${session.accessToken}`);
  }
  if (session?.activeWorkspaceId) {
    headers.set('X-Workspace-ID', session.activeWorkspaceId);
  }
  const response = await fetch(url, {
    ...init,
    headers,
  });

  if (!response.ok) {
    let payload: Record<string, unknown> | null = null;
    try {
      const parsed: unknown = await response.json();
      payload = typeof parsed === 'object' && parsed !== null
        ? (parsed as Record<string, unknown>)
        : null;
    } catch {
      // Keep the status-based fallback below for non-JSON responses.
    }
    const errorPayload =
      payload?.error && typeof payload.error === 'object'
        ? (payload.error as { code?: string; message?: string; details?: unknown })
        : undefined;
    const detail = typeof payload?.detail === 'string' ? payload.detail : undefined;
    const message =
      errorPayload?.message ??
      detail ??
      `API request failed (${response.status})`;
    throw new ApiError(response.status, message, errorPayload?.code, payload?.detail ?? errorPayload?.details);
  }

  return (await response.json()) as T;
}
