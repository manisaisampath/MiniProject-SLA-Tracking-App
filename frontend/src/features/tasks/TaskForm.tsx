import { useEffect, useState, type FormEvent } from "react";

import type { CreateTaskInput, Priority, Task } from "../../lib/types";

interface TaskFormProps {
  onSubmit: (input: CreateTaskInput) => void | boolean | Promise<void | boolean>;
  initialTask?: Task | null;
  onCancel?: () => void;
  submitting?: boolean;
}

export function TaskForm({
  onSubmit,
  initialTask = null,
  onCancel,
  submitting = false,
}: TaskFormProps) {
  const [title, setTitle] = useState(initialTask?.title ?? "");
  const [description, setDescription] = useState(initialTask?.description ?? "");
  const [priority, setPriority] = useState<Priority>(
    initialTask?.priority ?? "Medium",
  );
  const [validationError, setValidationError] = useState("");

  useEffect(() => {
    setTitle(initialTask?.title ?? "");
    setDescription(initialTask?.description ?? "");
    setPriority(initialTask?.priority ?? "Medium");
    setValidationError("");
  }, [initialTask]);

  async function handleSubmit(event: FormEvent<HTMLFormElement>) {
    event.preventDefault();
    const trimmedTitle = title.trim();
    if (!trimmedTitle) {
      setValidationError("Enter a task title.");
      return;
    }

    setValidationError("");
    const submitted = await onSubmit({
      title: trimmedTitle,
      description: description.trim() || null,
      priority,
    });
    if (submitted === false) {
      return;
    }
    setTitle("");
    setDescription("");
    setPriority("Medium");
  }

  return (
    <form className="task-form" onSubmit={handleSubmit} noValidate>
      <div className="form-heading">
        <div>
          <p className="eyebrow">Add to your workload</p>
          <h2>{initialTask ? "Edit task" : "Create a task"}</h2>
        </div>
        <span className="form-mark" aria-hidden="true">
          +
        </span>
      </div>
      <label className="field">
        <span>Task title</span>
        <input
          autoComplete="off"
          name="title"
          onChange={(event) => {
            setTitle(event.target.value);
            setValidationError("");
          }}
          placeholder="e.g. Review access request"
          value={title}
        />
      </label>
      {validationError && (
        <p className="field-error" role="alert">
          {validationError}
        </p>
      )}
      <label className="field">
        <span>Description <span className="muted">(optional)</span></span>
        <textarea
          name="description"
          onChange={(event) => setDescription(event.target.value)}
          placeholder="Add helpful context for the person doing the work"
          rows={3}
          value={description}
        />
      </label>
      <label className="field">
        <span>Priority</span>
        <select
          name="priority"
          onChange={(event) => setPriority(event.target.value as Priority)}
          value={priority}
        >
          <option value="High">High · 4 hours</option>
          <option value="Medium">Medium · 24 hours</option>
          <option value="Low">Low · 72 hours</option>
        </select>
      </label>
      <div className="form-actions">
        {initialTask && onCancel && (
          <button
            className="button button-secondary"
            disabled={submitting}
            onClick={onCancel}
            type="button"
          >
            Cancel
          </button>
        )}
        <button
          className="button button-primary form-submit"
          disabled={submitting}
          type="submit"
        >
          {submitting
            ? initialTask
              ? "Saving…"
              : "Creating…"
            : initialTask
              ? "Save changes"
              : "Create task"}
        </button>
      </div>
    </form>
  );
}
