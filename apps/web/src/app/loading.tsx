export default function GlobalLoading() {
  return (
    <div className="min-h-screen flex items-center justify-center bg-light-surface dark:bg-dark-surface p-6">
      <div className="flex items-center gap-3 px-4 py-3 rounded border border-light-outline-variant bg-light-surface-container-lowest dark:border-dark-outline-variant dark:bg-dark-surface-container-lowest">
        <span className="w-2 h-2 rounded-full bg-light-secondary dark:bg-dark-secondary" />
        <span className="font-label text-label-lg text-light-on-surface-variant dark:text-dark-on-surface-variant">
          Loading workspace...
        </span>
      </div>
    </div>
  );
}
