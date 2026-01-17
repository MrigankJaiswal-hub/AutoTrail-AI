export default function MetricCard({
  title,
  value,
  hint
}: { title: string; value: string; hint?: string }) {
  return (
    <div className="card metric">
      <div className="metric-title">{title}</div>
      <div className="metric-value">{value}</div>
      {hint && <div className="metric-hint">{hint}</div>}
    </div>
  );
}
