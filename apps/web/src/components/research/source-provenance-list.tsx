import type { TrendSourceReference } from '@trendpilot/contracts';
import { Badge } from '@/components/ui/badge';

export function SourceProvenanceList({ sources }: { sources: TrendSourceReference[] }) {
  return (
    <div className="flex flex-col gap-2">
      <h3 className="font-label text-label-lg text-light-on-surface dark:text-dark-on-surface">
        Supporting Discussions
      </h3>
      <ul className="flex flex-col gap-2">
        {sources.map((src) => (
          <li key={src.id} className="flex items-center justify-between gap-2 text-body-sm">
            <a
              href={src.url}
              target="_blank"
              rel="noreferrer"
              className="text-light-on-surface dark:text-dark-on-surface hover:underline truncate"
            >
              {src.title}
            </a>
            <Badge variant={src.credibility === 'High' ? 'success' : 'info'}>
              {src.platform} · {src.credibility}
            </Badge>
          </li>
        ))}
      </ul>
    </div>
  );
}
