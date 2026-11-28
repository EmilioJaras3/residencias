const BASE = "/api";

export class ApiError extends Error {
  readonly status: number;

  constructor(status: number, message: string) {
    super(message);
    this.name = "ApiError";
    this.status = status;
  }
}

export function projectionNotice(result?: { operation_status?: string; projection_status?: string }): string {
  return result?.operation_status === "partial" && result.projection_status === "pending"
    ? "Cambio guardado. Sincronización con la otra base pendiente."
    : "";
}

function csrf(): string {
  return localStorage.getItem("csrf_token") || "";
}

export async function api(path: string, opts: RequestInit = {}) {
  const headers: Record<string, string> = {
    "Content-Type": "application/json",
    ...(opts.headers as any),
  };
  if (opts.method && opts.method !== "GET") {
    headers["X-CSRF-Token"] = csrf();
  }
  const res = await fetch(BASE + path, { ...opts, headers, credentials: "include" });
  if (!res.ok) {
    const raw = await res.text();
    let detail: unknown;
    try { detail = JSON.parse(raw)?.detail; } catch { detail = raw; }
    const typedMessage = detail && typeof detail === "object" && "message" in detail ? detail.message : null;
    const message = typeof detail === "string" && detail
      ? detail
      : typeof typedMessage === "string" && typedMessage
        ? typedMessage
        : res.statusText || `HTTP ${res.status}`;
    throw new ApiError(res.status, message);
  }
  if (res.status === 204) return null;
  return res.json();
}

export const Auth = {
  login: (u: string, p: string) => api("/auth/login", { method: "POST", body: JSON.stringify({ username: u, password: p }) }),
  me: () => api("/auth/me"),
  logout: () => api("/auth/logout", { method: "POST" }),
};
