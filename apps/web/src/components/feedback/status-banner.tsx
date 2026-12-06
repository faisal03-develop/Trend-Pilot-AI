import { AlertTriangle, Info, ShieldCheck } from 'lucide-react';
import { cn } from '@/lib/utils';

export function StatusBanner({
  tone = 'warning',
  title,
  message,
}: {
  tone?: 'warning' | 'info' | 'neutral';
  title?: string;
  message: string;
}) {
  const styles =
    tone === 'warning'
      ? 'bg-warning-container text-on-warning-container'
      : tone === 'info'
        ? 'bg-info-container text-on-info-container'
        : 'border border-light-outline-variant bg-light-surface-container-low dark:border-dark-outline-variant dark:bg-dark-surface-container-low text-light-on-surface-variant dark:text-dark-on-surface-variant';

  const Icon = tone === 'warning' ? AlertTriangle : tone === 'info' ? Info : ShieldCheck;

  return (
    <div className={cn('p-3.5 rounded-sm flex items-start gap-2.5', styles)}>
      <Icon className="w-4 h-4 shrink-0 mt-0.5" aria-hidden="true" />
      <div className="flex flex-col gap-0.5">
        {title ? <span className="font-label text-label-lg">{title}</span> : null}
        <p className="font-body text-body-sm">{message}</p>
      </div>
    </div>
  );
}
