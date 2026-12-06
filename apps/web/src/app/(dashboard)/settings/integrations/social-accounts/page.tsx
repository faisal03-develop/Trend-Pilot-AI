import { SettingsShell } from '@/components/settings/settings-shell';
import { SocialAccountsPanel } from '@/features/integrations';

export default async function SocialAccountsPage({
  searchParams,
}: {
  searchParams: Promise<{ instagram?: string; linkedin?: string; reason?: string }>;
}) {
  const params = await searchParams;
  const platform = params.instagram !== undefined ? 'Instagram' : params.linkedin !== undefined ? 'LinkedIn' : null;
  const result = params.instagram ?? params.linkedin;

  let notice: string | undefined;
  if (platform && result === 'connected') {
    notice = `${platform} connected. Approved content can now be published to this account.`;
  } else if (platform && result === 'error') {
    const reason = params.reason ? ` (${params.reason.replaceAll('_', ' ')})` : '';
    notice = `${platform} authorization did not complete${reason}. Check the OAuth configuration and try again.`;
  }

  return (
    <SettingsShell
      title="Connected Accounts"
      description="Authorize social publishing targets and monitor OAuth token health."
    >
      <SocialAccountsPanel notice={notice} />
    </SettingsShell>
  );
}
