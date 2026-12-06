import { SettingsShell } from '@/components/settings/settings-shell';
import { IntegrationCard } from '@/components/integrations/integration-card';

export default function DataSourcesPage() {
  return (
    <SettingsShell
      title="Data Sources"
      description="Configure external trend ingestion pipelines and polling intervals."
    >
      <div className="grid grid-cols-1 md:grid-cols-2 gap-gutter-md">
        <IntegrationCard
          name="Hacker News"
          description="Ingests front-page engineering discussions and high-velocity Show HN threads."
          initialConnected={true}
          meta="Poll every 15m"
        />
        <IntegrationCard
          name="GitHub Trending & Discussions"
          description="Tracks open-source repository momentum and benchmark releases."
          initialConnected={true}
          meta="Poll every 30m"
        />
        <IntegrationCard
          name="Reddit (r/MachineLearning, r/LocalLLaMA)"
          description="Captures practitioner benchmarks, architecture tradeoffs, and Q&A."
          initialConnected={true}
          meta="Poll every 30m"
        />
        <IntegrationCard
          name="Google Trends"
          description="Monitors breakout developer search queries and regional velocity."
          initialConnected={true}
          meta="Poll every 1h"
        />
      </div>
    </SettingsShell>
  );
}
