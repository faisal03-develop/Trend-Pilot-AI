import { Check, Radar, Send, Sparkles } from 'lucide-react';
import { RECENT_ACTIVITY } from '@/services/mock-data';

const ACTIVITY_STYLES = {
  trend: {
    icon: Radar,
    badgeClass: 'bg-info-container text-on-info-container',
  },
  draft: {
    icon: Sparkles,
    badgeClass:
      'bg-light-secondary-container text-light-on-secondary-container dark:bg-dark-secondary-container dark:text-dark-on-secondary-container',
  },
  approved: {
    icon: Check,
    badgeClass: 'bg-success-container text-on-success-container',
  },
  published: {
    icon: Send,
    badgeClass:
      'bg-light-surface-container text-light-on-surface dark:bg-dark-surface-container dark:text-dark-on-surface',
  },
};

export function RecentActivity() {
  return (
    <div className="xl:col-span-4 flex flex-col gap-gutter-md">
      <h2 className="font-headline text-headline-md text-light-on-surface dark:text-dark-on-surface">
        Recent Activity
      </h2>
      <div className="rounded border border-light-outline-variant bg-light-surface-container-lowest dark:border-dark-outline-variant dark:bg-dark-surface-container-lowest divide-y divide-light-outline-variant dark:divide-dark-outline-variant">
        {RECENT_ACTIVITY.map((item) => {
          const style = ACTIVITY_STYLES[item.type];
          const Icon = style.icon;
          return (
            <div key={item.id} className="p-4 flex items-start gap-3">
              <span
                className={`w-7 h-7 rounded-xs flex items-center justify-center shrink-0 mt-0.5 ${style.badgeClass}`}
              >
                <Icon className="w-3.5 h-3.5" aria-hidden="true" />
              </span>
              <div className="flex flex-col gap-0.5 min-w-0">
                <p className="font-body text-body-md text-light-on-surface dark:text-dark-on-surface">
                  {item.title} <span className="font-medium">{item.highlight}</span>
                </p>
                <span className="font-body text-body-sm text-light-outline dark:text-dark-outline">
                  {item.subtitle}
                </span>
              </div>
            </div>
          );
        })}
      </div>
    </div>
  );
}
