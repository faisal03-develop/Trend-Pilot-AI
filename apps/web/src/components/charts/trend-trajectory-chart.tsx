export function TrendTrajectoryChart({ values }: { values: number[] }) {
  const stepX = values.length > 1 ? 344 / (values.length - 1) : 344;
  const points = values
    .map((y, idx) => `${Math.round(8 + idx * stepX)},${Math.max(8, Math.min(82, y))}`)
    .join(' ');
  const lastY = values.length > 0 ? Math.max(8, Math.min(82, values[values.length - 1])) : 10;

  return (
    <div className="p-3 rounded-sm border border-light-outline-variant dark:border-dark-outline-variant bg-light-surface dark:bg-dark-surface">
      <svg
        viewBox="0 0 360 90"
        className="w-full h-24 text-light-secondary dark:text-dark-secondary"
        fill="none"
        aria-label="Historical interest line chart"
      >
        <line
          x1="0"
          y1="22"
          x2="360"
          y2="22"
          stroke="currentColor"
          strokeOpacity="0.12"
          strokeDasharray="3 3"
        />
        <line
          x1="0"
          y1="52"
          x2="360"
          y2="52"
          stroke="currentColor"
          strokeOpacity="0.12"
          strokeDasharray="3 3"
        />
        <polyline
          points={points}
          stroke="currentColor"
          strokeWidth="2"
          strokeLinecap="round"
          strokeLinejoin="round"
        />
        <circle cx="352" cy={lastY} r="3.5" fill="currentColor" />
      </svg>
    </div>
  );
}
