import type { Task } from "../../lib/types";

interface TaskListProps {
  tasks: Task[];
  onEdit?: (task: Task) => void;
  onComplete?: (taskId: number) => void;
}

function formatDate(value: string): string {
  return new Intl.DateTimeFormat(undefined, {
    dateStyle: "medium",
    timeStyle: "short",
  }).format(new Date(value));
}

export function TaskList({ tasks, onEdit, onComplete }: TaskListProps) {
  if (tasks.length === 0) {
    return (
      <section className="task-list-panel" aria-label="Task list">
        <div className="section-heading">
          <div>
            <p className="eyebrow">Your workload</p>
            <h2>Tasks</h2>
          </div>
          <span className="count-pill">0</span>
        </div>
        <div className="empty-state">
          <span className="empty-icon" aria-hidden="true">
            ✓
          </span>
          <h3>No tasks yet</h3>
          <p>Create a task to start tracking its SLA deadline.</p>
        </div>
      </section>
    );
  }

  return (
    <section className="task-list-panel" aria-label="Task list">
      <div className="section-heading">
        <div>
          <p className="eyebrow">Your workload</p>
          <h2>Tasks</h2>
        </div>
        <span className="count-pill">{tasks.length}</span>
      </div>
      <ul className="task-list">
        {tasks.map((task) => (
          <li className="task-card" key={task.id}>
            <div className="task-main">
              <div className="task-title-row">
                <h3>{task.title}</h3>
                {task.is_overdue && (
                  <span className="status-badge status-overdue">Overdue</span>
                )}
              </div>
              {task.description && (
                <p className="task-description">{task.description}</p>
              )}
              <div className="task-meta">
                <span className={`priority-dot priority-${task.priority.toLowerCase()}`}>
                  {task.priority}
                </span>
                <span className="status-text">
                  {task.status === "completed" ? "Completed" : "Pending"}
                </span>
              </div>
            </div>
            <div className="task-dates">
              <p>
                <span>Created</span>
                <time dateTime={task.created_at}>{formatDate(task.created_at)}</time>
              </p>
              <p>
                <span>Due</span>
                <time dateTime={task.due_at}>{formatDate(task.due_at)}</time>
              </p>
              {task.completed_at && (
                <p>
                  <span>Completed</span>
                  <time dateTime={task.completed_at}>
                    {formatDate(task.completed_at)}
                  </time>
                </p>
              )}
            </div>
            {(onEdit || (onComplete && task.status === "pending")) && (
              <div className="task-actions">
                {onEdit && (
                  <button
                    className="button button-secondary"
                    onClick={() => onEdit(task)}
                    type="button"
                  >
                    Edit task
                  </button>
                )}
                {onComplete && task.status === "pending" && (
                  <button
                    className="button button-quiet"
                    onClick={() => onComplete(task.id)}
                    type="button"
                  >
                    Mark complete
                  </button>
                )}
              </div>
            )}
          </li>
        ))}
      </ul>
    </section>
  );
}
