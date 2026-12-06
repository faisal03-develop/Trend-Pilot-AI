'use client';

import { useCallback, useEffect, useState } from 'react';
import { Badge } from '@/components/ui/badge';
import { Button } from '@/components/ui/button';
import { StatusBanner } from '@/components/feedback/status-banner';
import {
  disconnectSocialAccount,
  getIntegrationStatus,
  getSocialAuthorizationUrl,
  listSocialAccounts,
  type IntegrationStatus,
  type PlatformStatus,
  type SocialAccount,
} from '@/services/integrations.service';

const PLATFORM_COPY: Record<string, { name: string; description: string }> = {
  linkedin: {
    name: 'LinkedIn',
    description:
      'Publish approved text and image posts to a LinkedIn personal profile. Tokens are refreshed automatically before expiry.',
  },
  instagram: {
    name: 'Instagram',
    description:
      'Publish approved JPEG posts to an Instagram professional account. Instagram fetches the image from public HTTPS storage.',
  },
};

function messageFor(error: unknown): string {
  return error instanceof Error ? error.message : 'The request could not be completed.';
}

function PlatformCard({
  platform,
  status,
  accounts,
  busy,
  onConnect,
  onDisconnect,
  disconnectingId,
}: {
  platform: string;
  status?: PlatformStatus;
  accounts: SocialAccount[];
  busy: boolean;
  onConnect: (platform: string) => void;
  onDisconnect: (accountId: string) => void;
  disconnectingId: string | null;
}) {
  const copy = PLATFORM_COPY[platform] ?? {
    name: platform,
    description: 'Publish approved content to this platform.',
  };
  const connected = accounts.some((account) => account.status === 'connected');
  const configured = status?.configured ?? false;

  return (
    <article className="rounded border border-light-outline-variant bg-light-surface-container-lowest dark:border-dark-outline-variant dark:bg-dark-surface-container-lowest p-5 flex flex-col justify-between gap-4">
      <div className="flex flex-col gap-3">
        <div className="flex items-center justify-between gap-2">
          <h2 className="font-headline text-headline-sm text-light-on-surface dark:text-dark-on-surface">
            {copy.name}
          </h2>
          <Badge variant={connected ? 'success' : configured ? 'neutral' : 'warning'}>
            {connected ? 'Connected' : configured ? 'Ready to connect' : 'Not configured'}
          </Badge>
        </div>
        <p className="font-body text-body-sm text-light-on-surface-variant dark:text-dark-on-surface-variant">
          {copy.description}
        </p>

        {!configured && status?.notes ? (
          <StatusBanner tone="warning" title="Configuration required" message={status.notes} />
        ) : null}

        {accounts.length > 0 ? (
          <div className="flex flex-col gap-2">
            {accounts.map((account) => (
              <div
                key={account.id}
                className="flex items-center justify-between gap-3 rounded-xs border border-light-outline-variant px-3 py-2 dark:border-dark-outline-variant"
              >
                <div className="min-w-0">
                  <p className="truncate font-label text-label-lg text-light-on-surface dark:text-dark-on-surface">
                    {account.display_name ?? account.external_account_id}
                  </p>
                  <p className="truncate font-mono text-mono-sm text-light-outline dark:text-dark-outline">
                    {account.account_type ?? 'professional'} · {account.external_account_id}
                  </p>
                </div>
                <Button
                  size="sm"
                  variant="secondary"
                  disabled={disconnectingId === account.id}
                  onClick={() => onDisconnect(account.id)}
                >
                  {disconnectingId === account.id ? 'Disconnecting…' : 'Disconnect'}
                </Button>
              </div>
            ))}
          </div>
        ) : null}
      </div>

      <div className="pt-3 border-t border-light-outline-variant dark:border-dark-outline-variant flex items-center justify-between gap-2">
        <span className="font-mono text-mono-sm text-light-outline dark:text-dark-outline">
          {status?.api_version ? `API ${status.api_version}` : 'OAuth 2.0'}
          {status?.requires_public_media ? ' · Public media required' : ''}
        </span>
        <Button
          size="sm"
          variant={connected ? 'secondary' : 'primary'}
          disabled={!configured || busy}
          onClick={() => onConnect(platform)}
        >
          {busy ? 'Opening…' : connected ? 'Connect another' : `Connect ${copy.name}`}
        </Button>
      </div>
    </article>
  );
}

export function SocialAccountsPanel({ notice }: { notice?: string }) {
  const [integration, setIntegration] = useState<IntegrationStatus | null>(null);
  const [accounts, setAccounts] = useState<SocialAccount[]>([]);
  const [loading, setLoading] = useState(true);
  const [busyPlatform, setBusyPlatform] = useState<string | null>(null);
  const [disconnectingId, setDisconnectingId] = useState<string | null>(null);
  const [error, setError] = useState<string | null>(null);

  const load = useCallback(async () => {
    try {
      const [status, socialAccounts] = await Promise.all([
        getIntegrationStatus(),
        listSocialAccounts(),
      ]);
      setIntegration(status);
      setAccounts(socialAccounts);
      setError(null);
    } catch (loadError) {
      setError(messageFor(loadError));
    } finally {
      setLoading(false);
    }
  }, []);

  useEffect(() => {
    // The fetch itself resolves asynchronously; this effect only starts it.
    // eslint-disable-next-line react-hooks/set-state-in-effect
    void load();
  }, [load]);

  async function handleConnect(platform: string) {
    setBusyPlatform(platform);
    setError(null);
    try {
      const url = await getSocialAuthorizationUrl(platform);
      window.location.assign(url);
    } catch (connectError) {
      setError(messageFor(connectError));
      setBusyPlatform(null);
    }
  }

  async function handleDisconnect(accountId: string) {
    setDisconnectingId(accountId);
    setError(null);
    try {
      await disconnectSocialAccount(accountId);
      setAccounts((current) => current.filter((account) => account.id !== accountId));
      await load();
    } catch (disconnectError) {
      setError(messageFor(disconnectError));
    } finally {
      setDisconnectingId(null);
    }
  }

  if (loading) {
    return (
      <p className="font-body text-body-sm text-light-on-surface-variant dark:text-dark-on-surface-variant">
        Loading connected accounts…
      </p>
    );
  }

  return (
    <div className="flex flex-col gap-4">
      {notice ? <StatusBanner tone="info" title="Connection update" message={notice} /> : null}
      {error ? <StatusBanner tone="warning" title="Social accounts unavailable" message={error} /> : null}
      <div className="grid grid-cols-1 md:grid-cols-2 gap-gutter-md">
        {['linkedin', 'instagram'].map((platform) => (
          <PlatformCard
            key={platform}
            platform={platform}
            status={integration?.platforms.find((item) => item.platform === platform)}
            accounts={accounts.filter((account) => account.platform === platform)}
            busy={busyPlatform === platform}
            onConnect={handleConnect}
            onDisconnect={handleDisconnect}
            disconnectingId={disconnectingId}
          />
        ))}
      </div>
    </div>
  );
}
