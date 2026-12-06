'use client';

import { useState } from 'react';
import { SettingsShell } from '@/components/settings/settings-shell';
import { FormField } from '@/components/forms/form-field';
import { Input } from '@/components/ui/input';
import { Button } from '@/components/ui/button';
import { siteConfig } from '@/config/site';

export default function ProfileSettingsPage() {
  const [name, setName] = useState<string>(siteConfig.defaultUser.name);
  const [title, setTitle] = useState<string>(siteConfig.defaultUser.title);
  const [saved, setSaved] = useState(false);

  return (
    <SettingsShell
      title="Profile Settings"
      description="Manage your personal identity and author signature."
    >
      <form
        onSubmit={(e) => {
          e.preventDefault();
          setSaved(true);
        }}
        className="max-w-2xl rounded border border-light-outline-variant bg-light-surface-container-lowest dark:border-dark-outline-variant dark:bg-dark-surface-container-lowest p-6 flex flex-col gap-4"
      >
        <FormField id="profile-name" label="Full Name">
          <Input id="profile-name" value={name} onChange={(e) => setName(e.target.value)} />
        </FormField>
        <FormField id="profile-title" label="Role Title">
          <Input id="profile-title" value={title} onChange={(e) => setTitle(e.target.value)} />
        </FormField>
        <FormField id="profile-email" label="Work Email">
          <Input id="profile-email" value={siteConfig.defaultUser.email} disabled />
        </FormField>
        <div className="flex items-center justify-between pt-2">
          <span className="font-label text-label-sm text-light-success-text dark:text-dark-success-text">
            {saved ? 'Profile changes saved' : ''}
          </span>
          <Button type="submit">Save Changes</Button>
        </div>
      </form>
    </SettingsShell>
  );
}
