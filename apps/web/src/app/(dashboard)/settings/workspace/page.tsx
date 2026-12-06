import { SettingsShell } from '@/components/settings/settings-shell';
import { FormField } from '@/components/forms/form-field';
import { Input } from '@/components/ui/input';
import { StatusBanner } from '@/components/feedback/status-banner';

export default function WorkspaceSettingsPage() {
  return (
    <SettingsShell
      title="Workspace Settings"
      description="Configure workspace identity, governance policies, and documentation."
    >
      <div className="max-w-2xl flex flex-col gap-4">
        <StatusBanner
          tone="info"
          title="Human-in-the-Loop Policy Active"
          message="All generated content requires explicit human approval in the Approval Queue before scheduling or publishing."
        />
        <div className="rounded border border-light-outline-variant bg-light-surface-container-lowest dark:border-dark-outline-variant dark:bg-dark-surface-container-lowest p-6 flex flex-col gap-4">
          <FormField id="ws-name" label="Workspace Name">
            <Input id="ws-name" defaultValue="Engineering Lead" />
          </FormField>
          <FormField id="ws-tz" label="Default Publishing Timezone">
            <Input id="ws-tz" defaultValue="America/Los_Angeles (UTC-8)" />
          </FormField>
        </div>
      </div>
    </SettingsShell>
  );
}
