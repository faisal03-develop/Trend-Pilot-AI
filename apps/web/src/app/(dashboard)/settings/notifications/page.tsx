'use client';

import { useState } from 'react';
import { SettingsShell } from '@/components/settings/settings-shell';

const ITEMS = [
  { id: 'approval', label: 'Approval Queue reminders', description: 'Notify when drafts require explicit sign-off.' },
  { id: 'trends', label: 'High-velocity trend alerts', description: 'Notify when a tracked topic crosses score 85.' },
  { id: 'published', label: 'Publishing confirmations', description: 'Send summary receipt after scheduled post delivery.' },
];

export default function NotificationsSettingsPage() {
  const [enabled, setEnabled] = useState<Record<string, boolean>>({
    approval: true,
    trends: true,
    published: true,
  });

  return (
    <SettingsShell
      title="Notification Preferences"
      description="Control in-app and email alerts for approvals, trend spikes, and publishing."
    >
      <div className="max-w-2xl rounded border border-light-outline-variant bg-light-surface-container-lowest dark:border-dark-outline-variant dark:bg-dark-surface-container-lowest divide-y divide-light-outline-variant dark:divide-dark-outline-variant">
        {ITEMS.map((item) => (
          <label
            key={item.id}
            className="p-4 flex items-center justify-between gap-4 cursor-pointer"
          >
            <div className="flex flex-col gap-0.5">
              <span className="font-label text-label-lg text-light-on-surface dark:text-dark-on-surface">
                {item.label}
              </span>
              <span className="font-body text-body-sm text-light-on-surface-variant dark:text-dark-on-surface-variant">
                {item.description}
              </span>
            </div>
            <input
              type="checkbox"
              checked={enabled[item.id]}
              onChange={(e) =>
                setEnabled((prev) => ({ ...prev, [item.id]: e.target.checked }))
              }
              className="rounded-xs border-light-outline-variant text-light-secondary focus:ring-light-secondary dark:border-dark-outline-variant"
            />
          </label>
        ))}
      </div>
    </SettingsShell>
  );
}
