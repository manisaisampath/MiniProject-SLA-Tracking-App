import { fireEvent, render, screen } from "@testing-library/react";
import userEvent from "@testing-library/user-event";
import { describe, expect, it, vi } from "vitest";

import { TaskForm } from "../../src/features/tasks/TaskForm";
import { TaskList } from "../../src/features/tasks/TaskList";
import type { Task } from "../../src/lib/types";

const task: Task = {
  id: 8,
  title: "Check backup",
  description: "Confirm the restore point",
  priority: "Low",
  status: "pending",
  created_at: "2026-01-01T10:00:00.000000Z",
  due_at: "2026-01-04T10:00:00.000000Z",
  updated_at: "2026-01-01T10:00:00.000000Z",
  completed_at: null,
  is_overdue: false,
};

describe("task actions", () => {
  it("allows editing and completing a pending task", async () => {
    const user = userEvent.setup();
    const onEdit = vi.fn();
    const onComplete = vi.fn();
    render(
      <TaskList tasks={[task]} onEdit={onEdit} onComplete={onComplete} />,
    );

    await user.click(screen.getByRole("button", { name: /edit task/i }));
    await user.click(screen.getByRole("button", { name: /mark complete/i }));

    expect(onEdit).toHaveBeenCalledWith(task);
    expect(onComplete).toHaveBeenCalledWith(task.id);
  });

  it("pre-populates task details and submits edits", async () => {
    const user = userEvent.setup();
    const onSubmit = vi.fn().mockResolvedValue(true);
    render(
      <TaskForm
        initialTask={task}
        onCancel={vi.fn()}
        onSubmit={onSubmit}
      />,
    );

    expect(screen.getByLabelText(/task title/i)).toHaveValue("Check backup");
    await user.clear(screen.getByLabelText(/task title/i));
    await user.type(screen.getByLabelText(/task title/i), "Verify backup");
    await user.selectOptions(screen.getByLabelText(/priority/i), "High");
    fireEvent.click(screen.getByRole("button", { name: /save changes/i }));

    expect(onSubmit).toHaveBeenCalledWith({
      title: "Verify backup",
      description: "Confirm the restore point",
      priority: "High",
    });
  });
});
