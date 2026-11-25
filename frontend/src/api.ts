const BASE = "/api";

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
    const text = await res.text();
    throw new Error(text || res.statusText);
  }
  if (res.status === 204) return null;
  return res.json();
}

export const Auth = {
  login: (u: string, p: string) => api("/auth/login", { method: "POST", body: JSON.stringify({ username: u, password: p }) }),
  me: () => api("/auth/me"),
  logout: () => api("/auth/logout", { method: "POST" }),
};
