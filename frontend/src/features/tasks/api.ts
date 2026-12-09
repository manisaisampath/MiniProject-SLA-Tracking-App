import { api } from "../../lib/api";
import type { CreateTaskInput, Task, UpdateTaskInput } from "../../lib/types";

interface TaskListResponse {
  items: Task[];
}

export function listTasks(): Promise<TaskListResponse> {
  return api.get<TaskListResponse>("/tasks");
}

export function createTask(input: CreateTaskInput): Promise<Task> {
  return api.post<Task>("/tasks", input);
}

export function getTask(taskId: number): Promise<Task> {
  return api.get<Task>(`/tasks/${taskId}`);
}

export function updateTask(
  taskId: number,
  input: UpdateTaskInput,
): Promise<Task> {
  return api.patch<Task>(`/tasks/${taskId}`, input);
}

export function completeTask(taskId: number): Promise<Task> {
  return api.post<Task>(`/tasks/${taskId}/complete`);
}
