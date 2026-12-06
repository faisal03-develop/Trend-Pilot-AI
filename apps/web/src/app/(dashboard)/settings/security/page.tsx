import { SettingsShell } from '@/components/settings/settings-shell';
import { Badge } from '@/components/ui/badge';

export default function SecuritySettingsPage() {
  return (
    <SettingsShell
      title="Security"
      description="Manage authentication sessions, API tokens, and workspace audit controls."
    >
      <div className="max-w-2xl rounded border border-light-outline-variant bg-light-surface-container-lowest dark:border-dark-outline-variant dark:bg-dark-surface-container-lowest p-6 flex flex-col gap-4">
        <div className="flex items-center justify-between">
          <div className="flex flex-col gap-0.5">
            <span className="font-label text-label-lg text-light-on-surface dark:text-dark-on-surface">
              Two-Factor Authentication
            </span>
            <span className="font-body text-body-sm text-light-on-surface-variant dark:text-dark-on-surface-variant">
              Hardware security key or TOTP authenticator app
            </span>
          </div>
          <Badge variant="success">Enabled</Badge>
        </div>
        <div className="pt-4 border-t border-light-outline-variant dark:border-dark-outline-variant flex items-center justify-between">
          <div className="flex flex-col gap-0.5">
            <span className="font-label text-label-lg text-light-on-surface dark:text-dark-on-surface">
              Active Session
            </span>
            <span className="font-mono text-mono-sm text-light-outline dark:text-dark-outline">
              Linux · Chrome · Current session
            </span>
          </div>
          <Badge variant="info">Verified</Badge>
        </div>
      </div>
    </SettingsShell>
  );
}
