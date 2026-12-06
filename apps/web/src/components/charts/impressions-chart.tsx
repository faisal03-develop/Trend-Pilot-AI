export function ImpressionsChart() {
  return (
    <div className="p-4 rounded-sm border border-light-outline-variant dark:border-dark-outline-variant bg-light-surface dark:bg-dark-surface">
      <svg
        viewBox="0 0 640 180"
        className="w-full h-44 text-light-secondary dark:text-dark-secondary"
        fill="none"
        aria-label="Impressions and engagement line chart"
      >
        <line
          x1="0"
          y1="45"
          x2="640"
          y2="45"
          stroke="currentColor"
          strokeOpacity="0.12"
          strokeDasharray="4 4"
        />
        <line
          x1="0"
          y1="90"
          x2="640"
          y2="90"
          stroke="currentColor"
          strokeOpacity="0.12"
          strokeDasharray="4 4"
        />
        <line
          x1="0"
          y1="135"
          x2="640"
          y2="135"
          stroke="currentColor"
          strokeOpacity="0.12"
          strokeDasharray="4 4"
        />
        <polyline
          points="12,145 96,128 180,132 264,96 348,88 432,62 516,44 624,24"
          stroke="currentColor"
          strokeWidth="2.25"
          strokeLinecap="round"
          strokeLinejoin="round"
        />
        <polyline
          points="12,158 96,150 180,144 264,126 348,118 432,102 516,94 624,78"
          stroke="#15803D"
          strokeWidth="1.75"
          strokeDasharray="4 3"
          strokeLinecap="round"
          strokeLinejoin="round"
        />
      </svg>
    </div>
  );
}
