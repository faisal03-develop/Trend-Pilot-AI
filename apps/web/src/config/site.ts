export const siteConfig = {
  name: 'TrendPilot AI',
  description:
    'AI-powered Trend Intelligence and Content Automation platform for engineering leaders, AI practitioners, and technology creators.',
  defaultWorkspace: {
    id: 'ws_eng_lead',
    initials: 'ET',
    name: 'Engineering Lead',
    roleLabel: 'Workspace',
  },
  defaultUser: {
    id: 'usr_alex',
    name: 'Alex Rivera',
    title: 'Staff AI Engineer',
    email: 'alex@trendpilot.ai',
    avatarUrl: '/images/avatar_alex.jpg',
  },
} as const;
