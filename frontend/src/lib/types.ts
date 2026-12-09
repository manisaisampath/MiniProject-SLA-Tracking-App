export type Priority = "High" | "Medium" | "Low";
export type TaskStatus = "pending" | "completed";

export interface Task {
  id: number;
  title: string;
  description: string | null;
  priority: Priority;
  status: TaskStatus;
  created_at: string;
  due_at: string;
  updated_at: string;
  completed_at: string | null;
  is_overdue: boolean;
}

export interface CreateTaskInput {
  title: string;
  description?: string | null;
  priority: Priority;
}

export interface UpdateTaskInput {
  title?: string;
  description?: string | null;
  priority?: Priority;
}

export interface DashboardSummary {
  as_of: string;
  total_tasks: number;
  pending_tasks: number;
  completed_tasks: number;
  overdue_tasks: number;
  by_priority: {
    high: number;
    medium: number;
    low: number;
  };
}

export interface ApiErrorDetail {
  code: string;
  message: string;
  fields?: Array<{ field: string; message: string }>;
}
