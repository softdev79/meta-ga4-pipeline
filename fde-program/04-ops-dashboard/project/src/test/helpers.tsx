import { QueryClient, QueryClientProvider } from "@tanstack/react-query";
import { cleanup, render } from "@testing-library/react";
import type { ReactNode } from "react";
import { afterEach, vi } from "vitest";
import type { Order, OrderSummary } from "../types";

// jsdom cannot scroll. Real browsers can, and new ones return a promise, so the stand-in does the same: it once crashed the page.
Element.prototype.scrollIntoView = () => Promise.resolve() as unknown as void;

afterEach(() => {
  cleanup();
  vi.unstubAllGlobals();
  location.hash = "";
});

export function show(node: ReactNode) {
  const client = new QueryClient({ defaultOptions: { queries: { retry: false } } });
  return { client, ...render(<QueryClientProvider client={client}>{node}</QueryClientProvider>) };
}

/** A pretend backend: give it an answer for each path, and look at `calls` afterwards. */
export function fakeBackend(routes: Record<string, (body: any, path: string) => unknown>) {
  const calls: { path: string; body: any }[] = [];
  vi.stubGlobal("fetch", async (path: string, init?: RequestInit) => {
    const body = init?.body ? JSON.parse(String(init.body)) : undefined;
    calls.push({ path, body });
    const route = Object.keys(routes).find((r) => path.split("?")[0] === r);
    if (!route) return new Response("{}", { status: 404 });
    const answer = routes[route]!(body, path);
    return answer instanceof Response ? answer : Response.json(answer);
  });
  return calls;
}

export const problem = (status: number, code: string, detail: string) => Response.json({ code, detail }, { status });

export const summary = (id: number, more: Partial<OrderSummary> = {}): OrderSummary => ({
  id, status: "paid", customer_id: 7, city: "Pune", warehouse: "BLR", payment_method: "upi", total_paise: 129_900, item_count: 1, version: 2,
  created_at: "2026-11-27T10:00:00Z", updated_at: "2026-11-27T10:05:00Z", ...more,
});

export const order = (id: number, more: Partial<Order> = {}): Order => ({
  ...summary(id), lines: [{ line_no: 1, sku: "MR-KIT-0001", name: "Steel Bottle Pro", quantity: 1, unit_price_paise: 129_900, discount_pct: 0 }],
  timeline: [], refunds: [], paid_paise: 129_900, allowed_moves: ["picking"], ...more,
});
