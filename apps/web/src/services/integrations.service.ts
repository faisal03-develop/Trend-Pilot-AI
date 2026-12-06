import { API_ENDPOINTS, apiRequest } from '@/lib/api';

export interface PlatformStatus {
  platform: string;
  configured: boolean;
  connected_accounts: number;
  api_version: string | null;
  scopes: string[];
  requires_public_media: boolean;
  notes: string | null;
}

export interface IntegrationStatus {
  ai: Record<string, unknown>;
  storage: Record<string, unknown>;
  email: Record<string, unknown>;
  platforms: PlatformStatus[];
  data_sources: Array<Record<string, unknown>>;
}

export interface SocialAccount {
  id: string;
  workspace_id: string;
  platform: string;
  external_account_id: string;
  display_name: string | null;
  avatar_url: string | null;
  account_type: string | null;
  status: string;
  scopes: string[];
  token_expires_at: string | null;
  last_error: string | null;
  capabilities: Record<string, unknown>;
}

interface AuthorizationResponse {
  authorization_url: string;
  state: string;
}

export async function getIntegrationStatus(): Promise<IntegrationStatus> {
  return apiRequest<IntegrationStatus>(API_ENDPOINTS.integrationsStatus);
}

export async function listSocialAccounts(platform?: string): Promise<SocialAccount[]> {
  const query = platform ? `?platform=${encodeURIComponent(platform)}` : '';
  return apiRequest<SocialAccount[]>(`${API_ENDPOINTS.socialAccounts}${query}`);
}

export async function getSocialAuthorizationUrl(platform: string): Promise<string> {
  const response = await apiRequest<AuthorizationResponse>(
    API_ENDPOINTS.socialAuthorize(platform),
  );
  return response.authorization_url;
}

export async function disconnectSocialAccount(accountId: string): Promise<void> {
  await apiRequest<{ message: string }>(API_ENDPOINTS.socialAccountById(accountId), {
    method: 'DELETE',
  });
}
