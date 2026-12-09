import type { DashboardSummary as DashboardSummaryData } from "../../lib/types";

interface DashboardSummaryProps {
  summary: DashboardSummaryData | null;
  loading?: boolean;
  error?: string;
  onRefresh?: () => void;
}

const primaryMetrics = [
  { key: "total_tasks", label: "Total tasks", className: "" },
  { key: "pending_tasks", label: "Pending", className: "" },
  { key: "completed_tasks", label: "Completed", className: "" },
  { key: "overdue_tasks", label: "Overdue", className: "metric-overdue" },
] as const;

export function DashboardSummary({
  summary,
  loading = false,
  error = "",
  onRefresh,
}: DashboardSummaryProps) {
  return (
    <section className="dashboard-panel" aria-label="SLA dashboard">
      <div className="section-heading dashboard-heading">
        <div>
          <p className="eyebrow">At a glance</p>
          <h2>Workload dashboard</h2>
        </div>
        {summary && (
          <p className="dashboard-as-of">
            Updated{" "}
            {new Intl.DateTimeFormat(undefined, {
              dateStyle: "medium",
              timeStyle: "short",
            }).format(new Date(summary.as_of))}
          </p>
        )}
        {onRefresh && (
          <button
            className="button button-secondary dashboard-refresh"
            disabled={loading}
            onClick={onRefresh}
            type="button"
          >
            Refresh
          </button>
        )}
      </div>
      {error ? (
        <p className="dashboard-message dashboard-error" role="alert">
          {error}
        </p>
      ) : loading || !summary ? (
        <p className="dashboard-message" role="status">
          Loading dashboard…
        </p>
      ) : (
        <>
          <div className="metric-grid">
            {primaryMetrics.map((metric) => (
              <article
                aria-label={metric.label}
                className={`metric-card ${metric.className}`}
                key={metric.key}
              >
                <span>{metric.label}</span>
                <strong>{summary[metric.key]}</strong>
              </article>
            ))}
          </div>
          <div
            className="priority-summary"
            role="group"
            aria-label="Tasks by priority"
          >
            <span className="priority-summary-title">Tasks by priority</span>
            <div className="priority-counts">
              <span>
                <i className="priority-indicator priority-high" />
                High <strong>{summary.by_priority.high}</strong>
              </span>
              <span>
                <i className="priority-indicator priority-medium" />
                Medium <strong>{summary.by_priority.medium}</strong>
              </span>
              <span>
                <i className="priority-indicator priority-low" />
                Low <strong>{summary.by_priority.low}</strong>
              </span>
            </div>
          </div>
        </>
      )}
    </section>
  );
}
