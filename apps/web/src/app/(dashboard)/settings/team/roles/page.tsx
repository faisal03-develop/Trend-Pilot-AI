import { SettingsShell } from '@/components/settings/settings-shell';
import { Badge } from '@/components/ui/badge';

const ROLES = [
  { name: 'Workspace Owner', permissions: 'Manage billing, data sources, integrations, and approve/publish content.' },
  { name: 'Content Reviewer', permissions: 'Inspect trends, edit drafts in Content Studio, and approve or reject in Approval Queue.' },
  { name: 'Contributor', permissions: 'Explore trends and generate drafts; cannot approve or schedule posts.' },
];

export default function TeamRolesPage() {
  return (
    <SettingsShell
      title="Roles & Permissions"
      description="Role-based access controls for TrendPilot AI workspace operations."
    >
      <div className="grid grid-cols-1 md:grid-cols-3 gap-gutter-md">
        {ROLES.map((role) => (
          <div
            key={role.name}
            className="rounded border border-light-outline-variant bg-light-surface-container-lowest dark:border-dark-outline-variant dark:bg-dark-surface-container-lowest p-5 flex flex-col gap-2"
          >
            <div className="flex items-center justify-between gap-2">
              <h2 className="font-headline text-headline-sm text-light-on-surface dark:text-dark-on-surface">
                {role.name}
              </h2>
              <Badge variant="info">RBAC</Badge>
            </div>
            <p className="font-body text-body-sm text-light-on-surface-variant dark:text-dark-on-surface-variant">
              {role.permissions}
            </p>
          </div>
        ))}
      </div>
    </SettingsShell>
  );
}
