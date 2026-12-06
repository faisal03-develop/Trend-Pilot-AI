import { SettingsShell } from '@/components/settings/settings-shell';
import { Badge } from '@/components/ui/badge';
import { DataTable, type TableColumn } from '@/components/tables/data-table';

interface TeamMember {
  id: string;
  name: string;
  email: string;
  role: string;
  status: string;
}

const MEMBERS: TeamMember[] = [
  { id: 'm1', name: 'Faisal Altaf', email: 'altaffaisal532@gmail.com', role: 'Workspace Owner', status: 'Active' },
  { id: 'm2', name: 'Faisal aLTAF', email: 'faisal@trendpilot.ai', role: 'Content Reviewer', status: 'Active' },
];

const COLUMNS: TableColumn<TeamMember>[] = [
  { key: 'name', header: 'Member', render: (m) => <span className="font-title text-title-md">{m.name}</span> },
  { key: 'email', header: 'Email', render: (m) => <span className="font-mono text-mono-sm text-light-outline dark:text-dark-outline">{m.email}</span> },
  { key: 'role', header: 'Role', render: (m) => <span className="font-body text-body-sm">{m.role}</span> },
  { key: 'status', header: 'Status', align: 'right', render: (m) => <Badge variant="success">{m.status}</Badge> },
];

export default function TeamMembersPage() {
  return (
    <SettingsShell
      title="Team Members"
      description="Manage collaborators and approval sign-off responsibilities."
    >
      <DataTable columns={COLUMNS} rows={MEMBERS} rowKey={(m) => m.id} />
    </SettingsShell>
  );
}
