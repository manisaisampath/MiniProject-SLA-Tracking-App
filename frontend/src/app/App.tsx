import { useCallback, useEffect, useState } from "react";

import { ApiError } from "../lib/api";
import type { DashboardSummary as DashboardSummaryData } from "../lib/types";
import { getDashboardSummary } from "../features/dashboard/api";
import { DashboardSummary } from "../features/dashboard/DashboardSummary";
import { TaskPage } from "../features/tasks/TaskPage";

export function App() {
  const [summary, setSummary] = useState<DashboardSummaryData | null>(null);
  const [dashboardLoading, setDashboardLoading] = useState(true);
  const [dashboardError, setDashboardError] = useState("");
  const [refreshSignal, setRefreshSignal] = useState(0);

  const refreshDashboard = useCallback(async () => {
    setDashboardError("");
    setDashboardLoading(true);
    try {
      setSummary(await getDashboardSummary());
    } catch (caught) {
      setDashboardError(
        caught instanceof ApiError
          ? caught.message
          : "The dashboard could not be loaded. Please try again.",
      );
    } finally {
      setDashboardLoading(false);
    }
  }, []);

  const refreshAll = useCallback(() => {
    setRefreshSignal((current) => current + 1);
    void refreshDashboard();
  }, [refreshDashboard]);

  useEffect(() => {
    void refreshDashboard();
  }, [refreshDashboard]);

  return (
    <div className="app-shell">
      <header className="app-header">
        <p className="eyebrow">Operations workspace</p>
        <h1>SLA Task Tracking</h1>
        <p className="header-summary">
          Keep work visible, deadlines clear, and service commitments on track.
        </p>
      </header>
      <main id="main-content" className="app-content">
        <DashboardSummary
          error={dashboardError}
          loading={dashboardLoading}
          onRefresh={refreshAll}
          summary={summary}
        />
        <TaskPage
          onTaskChanged={refreshDashboard}
          refreshSignal={refreshSignal}
        />
      </main>
    </div>
  );
}
