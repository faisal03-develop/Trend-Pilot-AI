import type {
  ActivityFeedItem,
  AiRecommendation,
  AnalyticsKpi,
  ContentDraft,
  ContentIdea,
  FormatPerformanceMetric,
  TopPostMetric,
  TrendItem,
  WorkspaceSummary,
} from '@trendpilot/contracts';
import type { CalendarSlotItem, OverviewKpi, PipelineStageMetric } from '@/types';

export const WORKSPACES: WorkspaceSummary[] = [
  { id: 'ws_eng_lead', initials: 'ET', name: 'Engineering Lead', roleLabel: 'Workspace' },
  { id: 'ws_ai_research', initials: 'AR', name: 'AI Research Lab', roleLabel: 'Workspace' },
  { id: 'ws_devrel', initials: 'DR', name: 'DevRel Team', roleLabel: 'Workspace' },
];

export const OVERVIEW_KPIS: OverviewKpi[] = [
  {
    id: 'trends-discovered',
    label: 'Trends Discovered',
    value: '142',
    delta: '+18.4%',
    comparison: 'vs 120 last 7d',
    sparklinePoints: '2,24 14,20 26,21 38,14 50,15 62,7 70,4',
  },
  {
    id: 'ideas-generated',
    label: 'Ideas Generated',
    value: '38',
    delta: '+12.0%',
    comparison: 'vs 34 last 7d',
    sparklinePoints: '2,22 14,19 26,16 38,17 50,11 62,12 70,6',
  },
  {
    id: 'awaiting-approval',
    label: 'Awaiting Approval',
    value: '4',
    badgeText: 'Review',
    comparison: 'Explicit sign-off required',
    actionHref: '/approvals',
    actionLabel: 'Review',
  },
  {
    id: 'published-posts',
    label: 'Published Posts',
    value: '19',
    delta: '+26.7%',
    comparison: 'vs 15 last 30d',
    sparklinePoints: '2,25 14,22 26,18 38,19 50,12 62,9 70,5',
  },
];

export const PIPELINE_STAGES: PipelineStageMetric[] = [
  {
    id: 'drafts',
    label: 'Drafts',
    count: 7,
    widthClass: 'w-1/4',
    icon: 'file-edit',
    barColorClass: 'bg-light-outline dark:bg-dark-outline',
    iconColorClass: 'text-light-outline dark:text-dark-outline',
  },
  {
    id: 'awaiting-approval',
    label: 'Awaiting Approval',
    count: 4,
    widthClass: 'w-1/6',
    icon: 'clock',
    barColorClass: 'bg-warning',
    iconColorClass: 'text-warning',
  },
  {
    id: 'scheduled',
    label: 'Scheduled',
    count: 6,
    widthClass: 'w-1/5',
    icon: 'calendar-check',
    barColorClass: 'bg-light-secondary dark:bg-dark-secondary',
    iconColorClass: 'text-light-secondary dark:text-dark-secondary',
  },
  {
    id: 'published',
    label: 'Published',
    count: 19,
    widthClass: 'w-3/5',
    icon: 'check-circle-2',
    barColorClass: 'bg-success',
    iconColorClass: 'text-light-success-text dark:text-dark-success-text',
  },
];

export const TREND_ITEMS: TrendItem[] = [
  {
    id: 'ai-coding-agents',
    slug: 'ai-coding-agents',
    title: 'AI Coding Agents',
    category: 'AI & Machine Learning',
    score: 94,
    lifecycle: 'growing',
    momentumDelta: '+34%',
    sourceCount: 24,
    detectedLabel: '2h ago',
    updatedLabel: 'Updated 14m ago',
    summary:
      'Autonomous multi-file refactoring and repository-aware coding agents are shifting from IDE autocomplete to asynchronous PR-level workflows.',
    whyTrending:
      'Driven by 3 major open-source agent benchmarks released this week, sparking 1,400+ comments across Hacker News and GitHub Discussions on sandboxing and test verification.',
    breakdown: { velocity: 96, diversity: 91, engagement: 95 },
    sparkline: [20, 17, 18, 11, 8, 3],
    trajectory: [78, 68, 62, 46, 39, 22, 10],
    relatedTopics: ['Deterministic Evals', 'MCP Protocols', 'Sandbox Execution'],
    opportunities: [
      'Compare synchronous IDE copilot UX vs asynchronous PR-generating agents.',
      'Break down how to build deterministic CI gates for agent-authored code.',
    ],
    sources: [
      {
        id: 'src-hn-1',
        platform: 'Hacker News',
        title: 'Sandboxed execution loops for autonomous PRs',
        url: 'https://news.ycombinator.com',
        credibility: 'High',
        publishedAt: '2026-12-03T16:10:00Z',
      },
      {
        id: 'src-gh-1',
        platform: 'GitHub',
        title: 'SWE-bench Verified: failure modes in multi-file edits',
        url: 'https://github.com',
        credibility: 'Verified',
        publishedAt: '2026-12-03T14:30:00Z',
      },
    ],
  },
  {
    id: 'multimodal-models',
    slug: 'multimodal-models',
    title: 'Multimodal AI Models',
    category: 'AI & Machine Learning',
    score: 89,
    lifecycle: 'growing',
    momentumDelta: '+21%',
    sourceCount: 19,
    detectedLabel: '5h ago',
    updatedLabel: 'Updated 38m ago',
    summary:
      'Unified vision-audio-text models are lowering latency for real-time UI inspection, document parsing, and live voice-assisted developer tools.',
    whyTrending:
      'New pricing drops on native multimodal inference have unlocked batch document and screenshot workflows that were previously cost-prohibitive.',
    breakdown: { velocity: 88, diversity: 90, engagement: 89 },
    sparkline: [18, 15, 16, 12, 9, 6],
    trajectory: [72, 66, 58, 52, 41, 29, 18],
    relatedTopics: ['Vision-Language Models', 'Structured Extraction', 'Edge Inference'],
    opportunities: [
      'Share a cost-per-page benchmark for multimodal PDF extraction vs OCR pipelines.',
      'Explain practical prompt caching strategies for screenshot-heavy evaluations.',
    ],
    sources: [
      {
        id: 'src-yt-2',
        platform: 'YouTube',
        title: 'Native multimodal extraction vs legacy OCR latency',
        url: 'https://youtube.com',
        credibility: 'High',
        publishedAt: '2026-12-03T12:00:00Z',
      },
      {
        id: 'src-rd-2',
        platform: 'Reddit',
        title: 'r/LocalLLaMA: Cost breakdown on batch vision inference',
        url: 'https://reddit.com',
        credibility: 'Verified',
        publishedAt: '2026-12-03T10:15:00Z',
      },
    ],
  },
  {
    id: 'nextjs-ecosystem',
    slug: 'nextjs-ecosystem',
    title: 'Next.js Ecosystem',
    category: 'Web Development',
    score: 85,
    lifecycle: 'peaking',
    momentumDelta: '+18%',
    sourceCount: 16,
    detectedLabel: '8h ago',
    updatedLabel: 'Updated 1h ago',
    summary:
      'Production teams are publishing real-world telemetry on Partial Prerendering (PPR), Server Actions, and edge caching tradeoffs.',
    whyTrending:
      'Several high-traffic SaaS engineering blogs shared migration postmortems comparing cold-start latency and bundle sizes.',
    breakdown: { velocity: 84, diversity: 82, engagement: 89 },
    sparkline: [19, 14, 10, 7, 6, 7],
    trajectory: [75, 58, 44, 30, 22, 18, 21],
    relatedTopics: ['React Server Components', 'Partial Prerendering', 'Edge Caching'],
    opportunities: [
      'Summarize 3 concrete TTFB lessons from migrating a SaaS dashboard to PPR.',
      'Outline when Server Actions simplify forms vs when REST endpoints remain clearer.',
    ],
    sources: [
      {
        id: 'src-hn-3',
        platform: 'Hacker News',
        title: 'Production TTFB telemetry after migrating to PPR',
        url: 'https://news.ycombinator.com',
        credibility: 'High',
        publishedAt: '2026-12-03T09:00:00Z',
      },
      {
        id: 'src-gt-3',
        platform: 'Google Trends',
        title: 'Rising search interest: Next.js caching strategies',
        url: 'https://trends.google.com',
        credibility: 'Verified',
        publishedAt: '2026-12-03T08:00:00Z',
      },
    ],
  },
  {
    id: 'agentic-ai',
    slug: 'agentic-ai',
    title: 'Agentic AI',
    category: 'AI & Machine Learning',
    score: 82,
    lifecycle: 'emerging',
    momentumDelta: '+29%',
    sourceCount: 14,
    detectedLabel: '11h ago',
    updatedLabel: 'Updated 2h ago',
    summary:
      'Standardized tool-calling schemas, human-in-the-loop approval gates, and state-machine orchestration are replacing fragile prompt chains.',
    whyTrending:
      'Enterprise engineering teams are prioritizing auditability and explicit human sign-off before allowing agents to trigger external APIs.',
    breakdown: { velocity: 86, diversity: 79, engagement: 81 },
    sparkline: [22, 20, 18, 13, 10, 5],
    trajectory: [82, 74, 64, 52, 38, 28, 16],
    relatedTopics: ['Human-in-the-Loop', 'State Machines', 'Tool Guardrails'],
    opportunities: [
      'Explain why explicit approval queues outperform autonomous execution in B2B SaaS.',
      'Diagram a minimal state-machine pattern for bounded agent retries.',
    ],
    sources: [
      {
        id: 'src-gh-4',
        platform: 'GitHub',
        title: 'Typed state-machine orchestration patterns for tool calls',
        url: 'https://github.com',
        credibility: 'Verified',
        publishedAt: '2026-12-03T07:45:00Z',
      },
    ],
  },
  {
    id: 'python-performance',
    slug: 'python-performance',
    title: 'Python Performance Optimization',
    category: 'Software Engineering',
    score: 78,
    lifecycle: 'growing',
    momentumDelta: '+11%',
    sourceCount: 12,
    detectedLabel: '1d ago',
    updatedLabel: 'Updated 4h ago',
    summary:
      'Free-threaded Python builds and Rust-backed extension modules are accelerating CPU-bound preprocessing in AI inference pipelines.',
    whyTrending:
      'Benchmarks comparing nogil worker pools against multiprocessing setups gained strong traction among backend and ML platform engineers.',
    breakdown: { velocity: 76, diversity: 80, engagement: 79 },
    sparkline: [21, 19, 17, 15, 12, 9],
    trajectory: [74, 70, 62, 55, 48, 39, 32],
    relatedTopics: ['Free-threaded Python', 'PyO3', 'Async Pipelines'],
    opportunities: [
      'Clarify when free-threaded Python helps inference glue code vs when C extensions already drop the GIL.',
    ],
    sources: [
      {
        id: 'src-hn-5',
        platform: 'Hacker News',
        title: 'Benchmarks: Free-threaded Python in production workers',
        url: 'https://news.ycombinator.com',
        credibility: 'High',
        publishedAt: '2026-12-02T19:00:00Z',
      },
    ],
  },
];

export const RECENT_ACTIVITY: ActivityFeedItem[] = [
  {
    id: 'act-1',
    type: 'trend',
    title: 'New trend discovered:',
    highlight: 'AI Coding Agents',
    subtitle: '24 sources · 14m ago',
  },
  {
    id: 'act-2',
    type: 'draft',
    title: 'Content draft generated for',
    highlight: 'Agentic AI',
    subtitle: 'Added to Approval Queue · 42m ago',
  },
  {
    id: 'act-3',
    type: 'approved',
    title: 'Post approved for',
    highlight: 'Next.js Ecosystem',
    subtitle: 'Scheduled for Dec 4, 09:00 · 3h ago',
  },
  {
    id: 'act-4',
    type: 'published',
    title: 'Post published to',
    highlight: 'LinkedIn',
    subtitle: '4,210 impressions · Yesterday',
  },
];

export const RECOMMENDED_IDEAS: ContentIdea[] = [
  {
    id: 'idea-1',
    trendId: 'ai-coding-agents',
    trendTitle: 'AI Coding Agents',
    format: 'carousel',
    title: 'Why deterministic test harnesses matter more than agent prompts',
    rationale:
      'Engineering discussions on Hacker News show 3x higher engagement on reliability tradeoffs than raw capability demos.',
    score: 94,
  },
  {
    id: 'idea-2',
    trendId: 'nextjs-ecosystem',
    trendTitle: 'Next.js Ecosystem',
    format: 'text',
    title: 'Partial Prerendering in production: 3 latency lessons',
    rationale:
      'Frontend architects are actively comparing TTFB numbers after the latest release; practical benchmarks perform strongly with your audience.',
    score: 85,
  },
  {
    id: 'idea-3',
    trendId: 'python-performance',
    trendTitle: 'Python Performance',
    format: 'image',
    title: 'When free-threaded Python actually speeds up AI pipelines',
    rationale:
      'High-intent developer searches are rising around GIL-free concurrency; a clear visual comparison fills an underserved gap.',
    score: 78,
  },
];

export const INITIAL_DRAFTS: ContentDraft[] = [
  {
    id: 'draft-verification-harnesses',
    title: 'AI Coding Agents — Verification Harnesses',
    trendId: 'ai-coding-agents',
    trendTitle: 'AI Coding Agents',
    platform: 'linkedin',
    format: 'image',
    status: 'awaiting_approval',
    qualityScore: 92,
    body: `Most teams evaluating AI coding agents spend 90% of their time comparing model prompts and 10% on verification harnesses.

In production, that ratio should be inverted.

After reviewing 24 engineering postmortems this week, three patterns stood out:
1. Sandboxed test runners catch 4x more regressions than static lint rules alone.
2. Small, scoped PRs (< 150 lines) get merged 3.2x faster than whole-feature rewrites.
3. Explicit human approval gates prevent silent dependency drift.

Prompt quality gets you to a demo. Deterministic feedback loops get you to production.

How are you gating agent-authored PRs in your CI pipeline?

#AIAgents #SoftwareEngineering #DevTools`,
    hashtags: ['#AIAgents', '#SoftwareEngineering', '#DevTools'],
    suggestedHashtags: ['#AgenticWorkflows', '#EngineeringLeadership'],
    angle: 'Practical Architecture Lesson (Recommended)',
    targetAudience: 'Staff & Senior Engineers',
    tone: 'Analytical',
    lengthPreset: 'Medium (150–250 words)',
    language: 'English (US)',
    ctaPreference: 'Ask an open engineering question',
    imagePrompt:
      'Minimalist technical architecture diagram of an AI coding agent verification loop, deep indigo on off-white',
    imageUrl: '/images/post_diagram_agentic.jpg',
    slides: [
      { id: 's1', index: 1, title: 'Why Verification Beats Prompting', body: 'Inverting the 90/10 evaluation ratio in production.' },
      { id: 's2', index: 2, title: 'Sandboxed Test Runners', body: 'Catch 4x more regressions before human review.' },
      { id: 's3', index: 3, title: 'Scoped PR Sizing (<150 LOC)', body: 'Merge 3.2x faster with bounded blast radius.' },
      { id: 's4', index: 4, title: 'Human Approval Gates', body: 'Explicit sign-off prevents silent dependency drift.' },
    ],
    factualWarning:
      'Confirm the "3.2x faster merge" figure against the linked SWE-bench engineering postmortem before approving.',
    supportingSources: [
      { label: '1. Hacker News: Sandboxed PR Agents', href: 'https://news.ycombinator.com' },
      { label: '2. GitHub: SWE-bench Verified Notes', href: 'https://github.com' },
    ],
    versionNote: 'v2 · Tone tuned to Analytical · 42m ago',
    createdLabel: 'Generated 42m ago',
  },
  {
    id: 'draft-hitl-approval-gates',
    title: 'Human-in-the-loop approval gates in B2B SaaS',
    trendId: 'agentic-ai',
    trendTitle: 'Agentic AI',
    platform: 'linkedin',
    format: 'carousel',
    status: 'awaiting_approval',
    qualityScore: 89,
    body: `Why human-in-the-loop approval gates outperform autonomous execution in B2B SaaS workflows.

Teams adopting tool-calling agents quickly hit a trust ceiling: a 98% accuracy rate still produces 1 bad external write every 50 runs.

A minimal approval state machine solves this:
- Draft and validate payloads deterministically
- Surface provenance and factual checks in a review queue
- Require explicit sign-off before scheduling or publishing

Reliability compounds faster than autonomy.`,
    hashtags: ['#AgenticAI', '#SystemsDesign', '#B2BSaaS'],
    suggestedHashtags: ['#AIArchitecture', '#HumanInTheLoop'],
    angle: 'Practical Architecture Lesson (Recommended)',
    targetAudience: 'AI Founders & CTOs',
    tone: 'Analytical',
    lengthPreset: 'Medium (150–250 words)',
    language: 'English (US)',
    ctaPreference: 'Invite benchmark comparisons',
    slides: [
      { id: 'h1', index: 1, title: 'The 98% Accuracy Trap', body: 'Why autonomous external writes erode operator trust.' },
      { id: 'h2', index: 2, title: 'Deterministic Pre-Flight', body: 'Schema validation and factual claim flagging.' },
      { id: 'h3', index: 3, title: 'Explicit Approval Queue', body: 'One-click review with source provenance.' },
      { id: 'h4', index: 4, title: 'Scheduled Execution', body: 'Auditable state transitions with zero surprises.' },
      { id: 'h5', index: 5, title: 'Takeaway for Engineering Leads', body: 'Design for inspectability first.' },
    ],
    supportingSources: [
      { label: '1. GitHub: Typed State-Machine Orchestration', href: 'https://github.com' },
    ],
    versionNote: 'v1 · Carousel 5 slides · 2h ago',
    createdLabel: 'Generated 2h ago',
  },
  {
    id: 'draft-multimodal-ocr-benchmark',
    title: 'Multimodal document parsing vs legacy OCR pipelines',
    trendId: 'multimodal-models',
    trendTitle: 'Multimodal AI Models',
    platform: 'linkedin',
    format: 'text',
    status: 'awaiting_approval',
    qualityScore: 88,
    body: `Cost-per-page benchmark: native multimodal document parsing vs legacy OCR pipelines.

After benchmarking 10,000 technical PDFs with complex tables and code snippets:
- Legacy OCR + heuristic post-processing: 14.2% table structure error rate
- Native vision-language extraction with strict JSON schema: 2.1% error rate

When documents combine charts, multi-column layouts, and code blocks, end-to-end multimodal parsing removes three brittle pipeline stages.`,
    hashtags: ['#MultimodalAI', '#DataEngineering', '#MLOps'],
    suggestedHashtags: ['#DocumentAI', '#AIEngineering'],
    angle: 'Benchmark & Tradeoff Breakdown',
    targetAudience: 'Product Engineers',
    tone: 'Analytical',
    lengthPreset: 'Short (80–140 words)',
    language: 'English (US)',
    ctaPreference: 'Invite benchmark comparisons',
    supportingSources: [
      { label: '1. YouTube: Multimodal Extraction Benchmarks', href: 'https://youtube.com' },
    ],
    versionNote: 'v1 · Benchmark draft · 4h ago',
    createdLabel: 'Generated 4h ago',
  },
  {
    id: 'draft-python-free-threaded',
    title: 'Free-threaded Python in AI inference pipelines',
    trendId: 'python-performance',
    trendTitle: 'Python Performance',
    platform: 'linkedin',
    format: 'text',
    status: 'awaiting_approval',
    qualityScore: 85,
    body: `When free-threaded Python actually speeds up AI inference pipelines (and when it doesn't).

If your bottleneck is PyTorch tensor ops or Rust tokenizers, the GIL was already released during C/Rust execution.
Where nogil shines: high-fanout JSON serialization, feature hashing, and pure-Python pre/post-processing inside a single memory space without IPC serialization overhead.`,
    hashtags: ['#Python', '#Performance', '#AIEngineering'],
    suggestedHashtags: ['#BackendEngineering', '#MLSystems'],
    angle: 'Contrarian Engineering Take',
    targetAudience: 'Staff & Senior Engineers',
    tone: 'Educational',
    lengthPreset: 'Short (80–140 words)',
    language: 'English (US)',
    ctaPreference: 'No CTA (pure insight)',
    supportingSources: [
      { label: '1. Hacker News: Free-threaded Python Benchmarks', href: 'https://news.ycombinator.com' },
    ],
    versionNote: 'v1 · Technical note · 6h ago',
    createdLabel: 'Generated 6h ago',
  },
  {
    id: 'draft-nextjs-ppr-scheduled',
    title: 'Partial Prerendering in production: 3 latency lessons',
    trendId: 'nextjs-ecosystem',
    trendTitle: 'Next.js Ecosystem',
    platform: 'linkedin',
    format: 'text',
    status: 'scheduled',
    qualityScore: 91,
    body: `Partial Prerendering in production: 3 latency lessons from real SaaS telemetry.

1. Keep your static shell truly dependency-free from user cookies.
2. Co-locate Suspense boundaries with actual data waterfalls.
3. Measure P95 TTFB separately for shell vs streamed holes.`,
    hashtags: ['#NextJS', '#WebPerformance', '#Frontend'],
    suggestedHashtags: ['#ReactServerComponents'],
    angle: 'Practical Architecture Lesson (Recommended)',
    targetAudience: 'Product Engineers',
    tone: 'Analytical',
    lengthPreset: 'Medium (150–250 words)',
    language: 'English (US)',
    ctaPreference: 'Ask an open engineering question',
    supportingSources: [
      { label: '1. Hacker News: Production TTFB Telemetry', href: 'https://news.ycombinator.com' },
    ],
    versionNote: 'Approved · Scheduled Dec 4, 09:00',
    scheduledAt: '2026-12-04T09:00:00Z',
    scheduledLabel: 'Dec 4 · 09:00',
    createdLabel: 'Approved 3h ago',
  },
  {
    id: 'draft-mcp-carousel-scheduled',
    title: 'MCP Tool Protocols: Architecture patterns for engineering teams',
    trendId: 'ai-coding-agents',
    trendTitle: 'AI Coding Agents',
    platform: 'linkedin',
    format: 'carousel',
    status: 'scheduled',
    qualityScore: 90,
    body: `MCP Tool Protocols: Architecture patterns for engineering teams building internal developer tooling.`,
    hashtags: ['#MCP', '#AIAgents', '#PlatformEngineering'],
    suggestedHashtags: ['#DevTools'],
    angle: 'Practical Architecture Lesson (Recommended)',
    targetAudience: 'Staff & Senior Engineers',
    tone: 'Professional',
    lengthPreset: 'Medium (150–250 words)',
    language: 'English (US)',
    ctaPreference: 'Ask an open engineering question',
    supportingSources: [],
    versionNote: 'Approved · Scheduled Dec 7, 08:30',
    scheduledAt: '2026-12-07T08:30:00Z',
    scheduledLabel: 'Dec 7 · 08:30',
    createdLabel: 'Approved yesterday',
  },
  {
    id: 'draft-multimodal-scheduled',
    title: 'Multimodal extraction cost benchmarks vs OCR',
    trendId: 'multimodal-models',
    trendTitle: 'Multimodal AI Models',
    platform: 'linkedin',
    format: 'image',
    status: 'scheduled',
    qualityScore: 87,
    body: `Multimodal extraction cost benchmarks vs OCR across 10k engineering documents.`,
    hashtags: ['#MultimodalAI', '#MLOps'],
    suggestedHashtags: ['#DocumentParsing'],
    angle: 'Benchmark & Tradeoff Breakdown',
    targetAudience: 'AI Founders & CTOs',
    tone: 'Analytical',
    lengthPreset: 'Medium (150–250 words)',
    language: 'English (US)',
    ctaPreference: 'Invite benchmark comparisons',
    supportingSources: [],
    versionNote: 'Approved · Scheduled Dec 9, 10:00',
    scheduledAt: '2026-12-09T10:00:00Z',
    scheduledLabel: 'Dec 9 · 10:00',
    createdLabel: 'Approved 2d ago',
  },
];

export const CALENDAR_SLOTS: CalendarSlotItem[] = [
  {
    id: 'cal-1',
    draftId: 'pub-python-gil',
    dayOfMonth: 1,
    monthLabel: 'Dec',
    dateLabel: 'Dec 1 · 09:00',
    timeLabel: '09:00',
    title: 'Python 3.13 free-threaded pipeline benchmarks',
    shortLabel: 'Published · Python GIL',
    format: 'image',
    status: 'published',
  },
  {
    id: 'cal-2',
    draftId: 'pub-rag-evals',
    dayOfMonth: 2,
    monthLabel: 'Dec',
    dateLabel: 'Dec 2 · 08:30',
    timeLabel: '08:30',
    title: 'RAG latency tradeoffs in production SaaS',
    shortLabel: 'Published · RAG Evals',
    format: 'text',
    status: 'published',
  },
  {
    id: 'cal-3',
    draftId: 'draft-verification-harnesses',
    dayOfMonth: 3,
    monthLabel: 'Dec',
    dateLabel: 'Dec 3 · Pending',
    timeLabel: 'Draft',
    title: 'AI Coding Agents — Verification Harnesses',
    shortLabel: 'Draft · AI Agents',
    format: 'image',
    status: 'draft',
  },
  {
    id: 'cal-4',
    draftId: 'draft-nextjs-ppr-scheduled',
    dayOfMonth: 4,
    monthLabel: 'Dec',
    dateLabel: 'Dec 4 · 09:00',
    timeLabel: '09:00',
    title: 'Partial Prerendering in production: 3 latency lessons',
    shortLabel: '09:00 · Next.js PPR',
    format: 'text',
    status: 'scheduled',
  },
  {
    id: 'cal-5',
    draftId: 'draft-mcp-carousel-scheduled',
    dayOfMonth: 7,
    monthLabel: 'Dec',
    dateLabel: 'Dec 7 · 08:30',
    timeLabel: '08:30',
    title: 'MCP Tool Protocols: Architecture patterns for engineering teams',
    shortLabel: '08:30 · Carousel: MCP',
    format: 'carousel',
    status: 'scheduled',
  },
  {
    id: 'cal-6',
    draftId: 'draft-multimodal-scheduled',
    dayOfMonth: 9,
    monthLabel: 'Dec',
    dateLabel: 'Dec 9 · 10:00',
    timeLabel: '10:00',
    title: 'Multimodal extraction cost benchmarks vs OCR',
    shortLabel: '10:00 · Multimodal',
    format: 'image',
    status: 'scheduled',
  },
  {
    id: 'cal-7',
    draftId: 'draft-hitl-approval-gates',
    dayOfMonth: 11,
    monthLabel: 'Dec',
    dateLabel: 'Dec 11 · 09:00',
    timeLabel: '09:00',
    title: 'Human-in-the-loop approval gates in B2B SaaS',
    shortLabel: '09:00 · Agentic Evals',
    format: 'carousel',
    status: 'info',
  },
];

export const ANALYTICS_KPIS: AnalyticsKpi[] = [
  {
    id: 'impressions',
    label: 'Total Impressions',
    value: '84,210',
    delta: '+24.1% vs prev 30d',
    positive: true,
    footnote: 'Measured across LinkedIn',
  },
  {
    id: 'engagement-rate',
    label: 'Engagement Rate',
    value: '6.4%',
    delta: '+0.9% vs prev 30d',
    positive: true,
    footnote: 'Weighted average',
  },
  {
    id: 'reactions',
    label: 'Reactions',
    value: '2,840',
    delta: '+19.2% vs prev 30d',
    positive: true,
    footnote: 'Likes & insightful',
  },
  {
    id: 'comments',
    label: 'Comments',
    value: '412',
    delta: '+31.6% vs prev 30d',
    positive: true,
    footnote: 'Discussion threads',
  },
  {
    id: 'published',
    label: 'Published Posts',
    value: '19',
    delta: 'LinkedIn · Measured',
    positive: false,
    footnote: 'Explicitly approved',
  },
];

export const FORMAT_PERFORMANCE: FormatPerformanceMetric[] = [
  { format: 'carousel', label: 'Carousel', engagementRate: 7.8, widthPercent: 80 },
  { format: 'image', label: 'Image Post', engagementRate: 6.1, widthPercent: 60 },
  { format: 'text', label: 'Text Post', engagementRate: 5.2, widthPercent: 50 },
];

export const TOP_PERFORMING_POSTS: TopPostMetric[] = [
  {
    id: 'post-deterministic-evals',
    postId: 'pub-deterministic-evals',
    title: 'Deterministic evals for agentic workflows',
    format: 'carousel',
    impressions: 18420,
    engagementRate: 8.4,
    reactions: 892,
    comments: 146,
    publishedLabel: 'Nov 28, 09:00',
  },
  {
    id: 'post-python-gil',
    postId: 'pub-python-gil',
    title: 'Python 3.13 free-threaded pipeline benchmarks',
    format: 'image',
    impressions: 12890,
    engagementRate: 7.1,
    reactions: 614,
    comments: 88,
    publishedLabel: 'Dec 1, 09:00',
  },
  {
    id: 'post-rag-evals',
    postId: 'pub-rag-evals',
    title: 'RAG latency tradeoffs in production SaaS',
    format: 'text',
    impressions: 9640,
    engagementRate: 5.9,
    reactions: 410,
    comments: 54,
    publishedLabel: 'Dec 2, 08:30',
  },
];

export const AI_RECOMMENDATIONS: AiRecommendation[] = [
  {
    id: 'rec-1',
    title: 'Double down on Carousels',
    description:
      'Architecture carousels earn 1.5x higher comment depth than standalone text posts.',
  },
  {
    id: 'rec-2',
    title: 'Explore "Sandboxed Evals"',
    description:
      'Posts mentioning CI/CD verification outperform generic AI tool roundups by 42%.',
  },
];
