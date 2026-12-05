import { SettingsShell } from '@/components/settings/settings-shell';
import { Badge } from '@/components/ui/badge';

export default function BillingSettingsPage() {
  return (
    <SettingsShell
      title="Billing & Plan"
      description="Review workspace usage quotas and subscription details."
    >
      <div className="max-w-2xl rounded border border-light-outline-variant bg-light-surface-container-lowest dark:border-dark-outline-variant dark:bg-dark-surface-container-lowest p-6 flex flex-col gap-4">
        <div className="flex items-center justify-between">
          <div className="flex flex-col gap-0.5">
            <span className="font-headline text-headline-sm text-light-on-surface dark:text-dark-on-surface">
              Pro Workspace Plan
            </span>
            <span className="font-body text-body-sm text-light-on-surface-variant dark:text-dark-on-surface-variant">
              Up to 10 active trend sources and unlimited human-approved drafts
            </span>
          </div>
          <Badge variant="success">Active</Badge>
        </div>
        <div className="grid grid-cols-2 gap-3 pt-2">
          <div className="p-3 rounded-sm border border-light-outline-variant dark:border-dark-outline-variant">
            <span className="font-label text-label-sm text-light-outline dark:text-dark-outline">
              Trends Indexed (30d)
            </span>
            <p className="font-headline text-headline-md tabular-nums mt-1">142 / 500</p>
          </div>
          <div className="p-3 rounded-sm border border-light-outline-variant dark:border-dark-outline-variant">
            <span className="font-label text-label-sm text-light-outline dark:text-dark-outline">
              AI Draft Generations
            </span>
            <p className="font-headline text-headline-md tabular-nums mt-1">38 / 250</p>
          </div>
        </div>
      </div>
    </SettingsShell>
  );
}
