import { render, screen, within } from "@testing-library/react";
import { describe, expect, it, vi } from "vitest";

import { DashboardSummary } from "../../src/features/dashboard/DashboardSummary";
import type { DashboardSummary as DashboardSummaryData } from "../../src/lib/types";

const zeroSummary: DashboardSummaryData = {
  as_of: "2026-01-01T10:00:00.000000Z",
  total_tasks: 0,
  pending_tasks: 0,
  completed_tasks: 0,
  overdue_tasks: 0,
  by_priority: { high: 0, medium: 0, low: 0 },
};

describe("DashboardSummary", () => {
  it("shows all metrics and zero states", () => {
    render(<DashboardSummary summary={zeroSummary} />);

    const dashboard = screen.getByRole("region", { name: /sla dashboard/i });
    expect(within(dashboard).getByText("Total tasks")).toBeInTheDocument();
    expect(within(dashboard).getByText("Pending")).toBeInTheDocument();
    expect(within(dashboard).getByText("Completed")).toBeInTheDocument();
    expect(within(dashboard).getByText("Overdue")).toBeInTheDocument();
    expect(within(dashboard).getByText("High")).toBeInTheDocument();
    expect(within(dashboard).getByText("Medium")).toBeInTheDocument();
    expect(within(dashboard).getByText("Low")).toBeInTheDocument();
    expect(within(dashboard).getAllByText("0")).toHaveLength(7);
  });

  it("renders non-zero task and priority counts", () => {
    render(
      <DashboardSummary
        summary={{
          ...zeroSummary,
          total_tasks: 6,
          pending_tasks: 4,
          completed_tasks: 2,
          overdue_tasks: 1,
          by_priority: { high: 3, medium: 2, low: 1 },
        }}
      />,
    );

    const dashboard = screen.getByRole("region", { name: /sla dashboard/i });
    expect(within(dashboard).getByText("6")).toBeInTheDocument();
    expect(within(dashboard).getByText("4")).toBeInTheDocument();
    expect(within(dashboard).getByText("3")).toBeInTheDocument();
  });

  it("requests a refresh when the refresh control is activated", async () => {
    const onRefresh = vi.fn();
    render(
      <DashboardSummary summary={zeroSummary} onRefresh={onRefresh} />,
    );

    await screen.getByRole("button", { name: "Refresh" }).click();

    expect(onRefresh).toHaveBeenCalledOnce();
  });
});
