import type { ReactNode } from 'react';
import { PageHeader } from '@/components/layout/page-header';
import { SettingsNav } from './settings-nav';

export function SettingsShell({
  title,
  description,
  children,
}: {
  title: string;
  description: string;
  children: ReactNode;
}) {
  return (
    <div className="flex flex-col gap-gutter-lg">
      <PageHeader title={title} description={description} />
      <SettingsNav />
      {children}
    </div>
  );
}
