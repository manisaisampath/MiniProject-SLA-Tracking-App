import { useCallback, useEffect, useState } from "react";

import { ApiError } from "../../lib/api";
import type { CreateTaskInput, Task } from "../../lib/types";
import {
  completeTask,
  createTask,
  listTasks,
  updateTask,
} from "./api";
import { TaskForm } from "./TaskForm";
import { TaskList } from "./TaskList";

interface TaskPageProps {
  onTaskChanged?: () => void | Promise<void>;
  refreshSignal?: number;
}

export function TaskPage({
  onTaskChanged,
  refreshSignal = 0,
}: TaskPageProps) {
  const [tasks, setTasks] = useState<Task[]>([]);
  const [loading, setLoading] = useState(true);
  const [submitting, setSubmitting] = useState(false);
  const [error, setError] = useState("");
  const [editingTask, setEditingTask] = useState<Task | null>(null);

  const refreshTasks = useCallback(async () => {
    setError("");
    try {
      const response = await listTasks();
      setTasks(response.items);
    } catch (caught) {
      setError(
        caught instanceof ApiError
          ? caught.message
          : "Tasks could not be loaded. Please try again.",
      );
    } finally {
      setLoading(false);
    }
  }, []);

  useEffect(() => {
    void refreshTasks();
  }, [refreshSignal, refreshTasks]);

  async function handleCreate(input: CreateTaskInput): Promise<boolean> {
    setSubmitting(true);
    setError("");
    try {
      if (editingTask) {
        const updated = await updateTask(editingTask.id, input);
        setTasks((current) =>
          current.map((task) => (task.id === updated.id ? updated : task)),
        );
        setEditingTask(null);
      } else {
        const created = await createTask(input);
        setTasks((current) => [created, ...current]);
      }
      await onTaskChanged?.();
      return true;
    } catch (caught) {
      setError(
        caught instanceof ApiError
          ? caught.message
          : "The task could not be created. Please try again.",
      );
      return false;
    } finally {
      setSubmitting(false);
    }
  }

  async function handleComplete(taskId: number) {
    setError("");
    try {
      const completed = await completeTask(taskId);
      setTasks((current) =>
        current.map((task) => (task.id === completed.id ? completed : task)),
      );
      await onTaskChanged?.();
    } catch (caught) {
      setError(
        caught instanceof ApiError
          ? caught.message
          : "The task could not be completed. Please try again.",
      );
    }
  }

  return (
    <div className="task-page">
      <TaskForm
        initialTask={editingTask}
        onCancel={() => setEditingTask(null)}
        onSubmit={handleCreate}
        submitting={submitting}
      />
      <section className="task-workspace">
        {error && (
          <div className="notice notice-error" role="alert">
            <span>{error}</span>
            <button className="button button-quiet" onClick={() => void refreshTasks()}>
              Retry
            </button>
          </div>
        )}
        {loading ? (
          <p className="loading-state" role="status">
            Loading tasks…
          </p>
        ) : error && tasks.length === 0 ? (
          <div className="task-list-panel">
            <p className="loading-state">Tasks are unavailable until the service responds.</p>
          </div>
        ) : (
          <TaskList
            onComplete={(taskId) => void handleComplete(taskId)}
            onEdit={setEditingTask}
            tasks={tasks}
          />
        )}
      </section>
    </div>
  );
}
