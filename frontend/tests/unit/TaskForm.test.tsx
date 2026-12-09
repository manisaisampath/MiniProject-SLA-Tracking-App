import { fireEvent, render, screen } from "@testing-library/react";
import userEvent from "@testing-library/user-event";
import { describe, expect, it, vi } from "vitest";

import { TaskForm } from "../../src/features/tasks/TaskForm";

describe("TaskForm", () => {
  it("validates title and submits task details", async () => {
    const user = userEvent.setup();
    const onSubmit = vi.fn().mockResolvedValue(undefined);
    render(<TaskForm onSubmit={onSubmit} />);

    await user.click(screen.getByRole("button", { name: /create task/i }));
    expect(await screen.findByText(/enter a task title/i)).toBeInTheDocument();

    await user.type(screen.getByLabelText(/task title/i), "Fix alert routing");
    await user.selectOptions(screen.getByLabelText(/priority/i), "High");
    await user.type(screen.getByLabelText(/description/i), "Verify escalation");
    fireEvent.click(screen.getByRole("button", { name: /create task/i }));

    expect(onSubmit).toHaveBeenCalledWith({
      title: "Fix alert routing",
      description: "Verify escalation",
      priority: "High",
    });
  });
});
