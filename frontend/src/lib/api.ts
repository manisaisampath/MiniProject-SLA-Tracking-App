import type { ApiErrorDetail } from "./types";

export class ApiError extends Error {
  constructor(
    message: string,
    readonly status: number,
    readonly code: string,
    readonly fields: ApiErrorDetail["fields"] = [],
  ) {
    super(message);
    this.name = "ApiError";
  }
}

async function request<T>(path: string, init?: RequestInit): Promise<T> {
  let response: Response;
  try {
    response = await fetch(`/api${path}`, {
      ...init,
      headers: {
        "Content-Type": "application/json",
        ...init?.headers,
      },
    });
  } catch {
    throw new ApiError(
      "The service could not be reached. Check the connection and try again.",
      0,
      "network_error",
    );
  }

  let body: unknown = null;
  try {
    body = await response.json();
  } catch {
    if (response.ok) {
      throw new ApiError(
        "The service returned an invalid response.",
        response.status,
        "invalid_response",
      );
    }
  }
  if (!response.ok) {
    const errorBody = body as { error?: ApiErrorDetail } | null;
    const detail = errorBody?.error;
    throw new ApiError(
      detail?.message ?? "The request could not be completed.",
      response.status,
      detail?.code ?? "request_error",
      detail?.fields,
    );
  }

  return body as T;
}

export const api = {
  get: <T>(path: string) => request<T>(path),
  post: <T>(path: string, body?: unknown) =>
    request<T>(path, {
      method: "POST",
      ...(body === undefined ? {} : { body: JSON.stringify(body) }),
    }),
  patch: <T>(path: string, body: unknown) =>
    request<T>(path, {
      method: "PATCH",
      body: JSON.stringify(body),
    }),
};
