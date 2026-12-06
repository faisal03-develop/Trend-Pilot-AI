export * from './session';
import {
  API_ENDPOINTS,
  apiRequest,
  clearSession,
  getStoredSession,
  storeSession,
  type AuthSession,
} from '@/lib/api';

interface TokenPairResponse {
  access_token: string;
  refresh_token: string;
  expires_in: number;
  user: AuthSession['user'];
  workspaces: AuthSession['workspaces'];
}

export async function login(email: string, password: string): Promise<AuthSession> {
  const payload = await apiRequest<TokenPairResponse>(API_ENDPOINTS.authLogin, {
    method: 'POST',
    body: JSON.stringify({ email, password }),
  });
  const session: AuthSession = {
    accessToken: payload.access_token,
    refreshToken: payload.refresh_token,
    expiresIn: payload.expires_in,
    user: payload.user,
    workspaces: payload.workspaces,
    activeWorkspaceId: payload.workspaces[0]?.id,
  };
  storeSession(session);
  return session;
}

export async function register(input: {
  email: string;
  password: string;
  full_name: string;
  workspace_name: string;
}): Promise<AuthSession> {
  const payload = await apiRequest<TokenPairResponse>(API_ENDPOINTS.authRegister, {
    method: 'POST',
    body: JSON.stringify(input),
  });
  const session: AuthSession = {
    accessToken: payload.access_token,
    refreshToken: payload.refresh_token,
    expiresIn: payload.expires_in,
    user: payload.user,
    workspaces: payload.workspaces,
    activeWorkspaceId: payload.workspaces[0]?.id,
  };
  storeSession(session);
  return session;
}

export async function logout(): Promise<void> {
  const session = getStoredSession();
  if (!session) return;
  try {
    await apiRequest(API_ENDPOINTS.authLogout, {
      method: 'POST',
      body: JSON.stringify({ refresh_token: session.refreshToken, all_sessions: false }),
    });
  } finally {
    clearSession();
  }
}

export async function forgotPassword(email: string): Promise<void> {
  await apiRequest(API_ENDPOINTS.authForgotPassword, {
    method: 'POST',
    body: JSON.stringify({ email }),
  });
}

export async function resetPassword(token: string, newPassword: string): Promise<void> {
  await apiRequest(API_ENDPOINTS.authResetPassword, {
    method: 'POST',
    body: JSON.stringify({ token, new_password: newPassword }),
  });
}

export async function verifyEmail(token: string): Promise<unknown> {
  return apiRequest(API_ENDPOINTS.authVerifyEmail, {
    method: 'POST',
    body: JSON.stringify({ token }),
  });
}
