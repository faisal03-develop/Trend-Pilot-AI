import { env } from '@/config/env';
import { API_ENDPOINTS } from './endpoints';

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

interface TokenPairResponse {
  access_token: string;
  refresh_token: string;
  expires_in: number;
  user: AuthSession['user'];
  workspaces: AuthSession['workspaces'];
}

const SESSION_KEY = 'trendpilot.auth';

// Endpoints that must not trigger an automatic refresh/retry:
// a 401 from them means bad credentials, not an expired access token.
const NO_REFRESH_PATHS = new Set<string>([
  API_ENDPOINTS.authLogin,
  API_ENDPOINTS.authRegister,
  API_ENDPOINTS.authRefresh,
  API_ENDPOINTS.authLogout,
]);

let refreshInFlight: Promise<AuthSession | null> | null = null;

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

async function performRefresh(): Promise<AuthSession | null> {
  const current = getStoredSession();
  if (!current?.refreshToken) return null;
  try {
    const response = await fetch(`${env.apiUrl}${API_ENDPOINTS.authRefresh}`, {
      method: 'POST',
      headers: { 'Content-Type': 'application/json' },
      body: JSON.stringify({ refresh_token: current.refreshToken }),
    });
    if (!response.ok) return null;
    const payload = (await response.json()) as TokenPairResponse;
    const activeWorkspaceId =
      current.activeWorkspaceId &&
      payload.workspaces.some((workspace) => workspace.id === current.activeWorkspaceId)
        ? current.activeWorkspaceId
        : payload.workspaces[0]?.id;
    const next: AuthSession = {
      accessToken: payload.access_token,
      refreshToken: payload.refresh_token,
      expiresIn: payload.expires_in,
      user: payload.user,
      workspaces: payload.workspaces,
      activeWorkspaceId,
    };
    storeSession(next);
    return next;
  } catch {
    return null;
  }
}

function buildHeaders(init: RequestInit | undefined, session: AuthSession | null): Headers {
  const headers = new Headers(init?.headers);
  headers.set('Content-Type', headers.get('Content-Type') ?? 'application/json');
  if (session?.accessToken) {
    headers.set('Authorization', `Bearer ${session.accessToken}`);
  }
  if (session?.activeWorkspaceId) {
    headers.set('X-Workspace-ID', session.activeWorkspaceId);
  }
  return headers;
}

function send(url: string, init: RequestInit | undefined): Promise<Response> {
  return fetch(url, {
    ...init,
    headers: buildHeaders(init, getStoredSession()),
  });
}

export async function apiRequest<T>(
  path: string,
  init?: RequestInit,
): Promise<T> {
  const url = path.startsWith('http') ? path : `${env.apiUrl}${path}`;
  const canRefresh = !NO_REFRESH_PATHS.has(path);
  let response = await send(url, init);

  if (response.status === 401 && canRefresh && getStoredSession()?.refreshToken) {
    // Share one refresh across concurrent 401s so we don't rotate the token twice.
    refreshInFlight ??= performRefresh().finally(() => {
      refreshInFlight = null;
    });
    const refreshed = await refreshInFlight;
    if (refreshed) {
      response = await send(url, init);
    } else {
      // The refresh token is expired or revoked; force a clean sign-in.
      clearSession();
      if (typeof window !== 'undefined' && !window.location.pathname.startsWith('/login')) {
        // Full reload intentionally clears stale in-memory stores after sign-out.
        // eslint-disable-next-line @next/next/no-location-assign-relative-destination
        window.location.assign('/login');
      }
    }
  }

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
