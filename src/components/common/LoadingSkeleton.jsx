export function LoadingSkeleton({ label = 'Loading portal data' }) {
  return (
    <div className="portal-card loading-skeleton" role="status">
      <span className="loading-skeleton__label">{label}…</span>
      <div className="loading-skeleton__rows" aria-hidden="true">
        <div />
        <div />
        <div />
      </div>
    </div>
  );
}
