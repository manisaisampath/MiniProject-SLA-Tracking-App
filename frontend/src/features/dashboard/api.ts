import { api } from "../../lib/api";
import type { DashboardSummary as DashboardSummaryData } from "../../lib/types";

export function getDashboardSummary(): Promise<DashboardSummaryData> {
  return api.get<DashboardSummaryData>("/dashboard/summary");
}
