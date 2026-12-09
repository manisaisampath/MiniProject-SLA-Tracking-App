import { render, screen } from "@testing-library/react";
import { describe, expect, it } from "vitest";

import { TaskList } from "../../src/features/tasks/TaskList";
import type { Task } from "../../src/lib/types";

const task: Task = {
  id: 1,
  title: "Investigate outage",
  description: "Review service health",
  priority: "High",
  status: "pending",
  created_at: "2026-01-01T10:00:00.000000Z",
  due_at: "2026-01-01T14:00:00.000000Z",
  updated_at: "2026-01-01T10:00:00.000000Z",
  completed_at: null,
  is_overdue: true,
};

describe("TaskList", () => {
  it("shows a clear empty state", () => {
    render(<TaskList tasks={[]} />);

    expect(screen.getByText(/no tasks yet/i)).toBeInTheDocument();
  });

  it("shows task priority, timestamps, and overdue state", () => {
    render(<TaskList tasks={[task]} />);

    expect(screen.getByText("Investigate outage")).toBeInTheDocument();
    expect(screen.getByText("High")).toBeInTheDocument();
    expect(screen.getByText("Overdue")).toBeInTheDocument();
    expect(screen.getByText("Created")).toBeInTheDocument();
    expect(screen.getByText("Due")).toBeInTheDocument();
  });
});
