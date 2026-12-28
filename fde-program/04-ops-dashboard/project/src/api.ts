import type { Kpis, Order, OrderEvent, OrderPage, Session, Status, StockRow } from "./types";

/** An error the backend sent on purpose. `code` is stable, so the screen can react to it. */
export class Problem extends Error {
  constructor(
    readonly status: number,
    readonly code: string,
    message: string,
  ) {
    super(message);
  }
}

const KEY = "meridian-session";
let session: Session | null = JSON.parse(sessionStorage.getItem(KEY) ?? "null");
let onSignedOut = () => {};

export const currentSession = () => session;
export const whenSignedOut = (callback: () => void) => void (onSignedOut = callback);

export function signOut() {
  session = null;
  sessionStorage.removeItem(KEY);
  onSignedOut();
}

export async function request<T>(path: string, body?: unknown, headers: Record<string, string> = {}): Promise<T> {
  let answer: Response;
  try {
    answer = await fetch(path, {
      method: body === undefined ? "GET" : "POST",
      headers: {
        ...(session && { Authorization: `Bearer ${session.access_token}` }),
        ...(body !== undefined && { "Content-Type": "application/json" }),
        ...headers,
      },
      body: body === undefined ? undefined : JSON.stringify(body),
    });
  } catch {
    throw new Problem(0, "offline", "The server cannot be reached. Check your connection; we keep trying.");
  }
  if (answer.ok) return answer.json();
  const problem = await answer.json().catch(() => ({}));
  if (answer.status === 401 && session) signOut(); // the token ran out: back to the login page
  const detail = typeof problem.detail === "string" ? problem.detail : "Something went wrong. Please try again.";
  throw new Problem(answer.status, problem.code ?? "unknown", detail);
}

const query = (values: Record<string, string | number | boolean | undefined | null>) =>
  new URLSearchParams(
    Object.entries(values).flatMap(([k, v]) => (v === undefined || v === null || v === "" || v === false ? [] : [[k, String(v)]])),
  ).toString();

export async function signIn(username: string, password: string) {
  session = await request<Session>("/api/auth/login", { username, password });
  sessionStorage.setItem(KEY, JSON.stringify(session));
  return session;
}

export const api = {
  kpis: () => request<Kpis>("/api/ops/kpis"),
  events: () => request<OrderEvent[]>("/api/ops/events?limit=30"),
  orders: (filter: { status?: string; warehouse?: string; cursor?: string | null }) =>
    request<OrderPage>(`/api/orders?${query({ ...filter, limit: 25 })}`),
  order: (id: number) => request<Order>(`/api/orders/${id}`),
  move: (order: Order, to: Status, note?: string) =>
    request<Order>(`/api/orders/${order.id}/status`, { to, expected_version: order.version, note: note || null }),
  stock: (filter: { warehouse?: string; low?: boolean; q?: string }) => request<StockRow[]>(`/api/stock?${query(filter)}`),
  adjust: (row: StockRow, change: number, reason: string) =>
    request<StockRow>("/api/stock/adjust", { warehouse: row.warehouse, sku: row.sku, change, reason }),
};
