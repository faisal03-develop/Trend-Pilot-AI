'use client';

import { useState } from 'react';
import { Badge } from '@/components/ui/badge';
import { Button } from '@/components/ui/button';

export function IntegrationCard({
  name,
  description,
  initialConnected,
  meta,
}: {
  name: string;
  description: string;
  initialConnected: boolean;
  meta: string;
}) {
  const [connected, setConnected] = useState(initialConnected);

  return (
    <article className="rounded border border-light-outline-variant bg-light-surface-container-lowest dark:border-dark-outline-variant dark:bg-dark-surface-container-lowest p-5 flex flex-col justify-between gap-4">
      <div className="flex flex-col gap-2">
        <div className="flex items-center justify-between gap-2">
          <h2 className="font-headline text-headline-sm text-light-on-surface dark:text-dark-on-surface">
            {name}
          </h2>
          <Badge variant={connected ? 'success' : 'neutral'}>
            {connected ? 'Connected' : 'Disconnected'}
          </Badge>
        </div>
        <p className="font-body text-body-sm text-light-on-surface-variant dark:text-dark-on-surface-variant">
          {description}
        </p>
      </div>
      <div className="pt-3 border-t border-light-outline-variant dark:border-dark-outline-variant flex items-center justify-between gap-2">
        <span className="font-mono text-mono-sm text-light-outline dark:text-dark-outline">
          {meta}
        </span>
        <Button
          size="sm"
          variant={connected ? 'secondary' : 'primary'}
          onClick={() => setConnected((v) => !v)}
        >
          {connected ? 'Disconnect' : 'Connect'}
        </Button>
      </div>
    </article>
  );
}
