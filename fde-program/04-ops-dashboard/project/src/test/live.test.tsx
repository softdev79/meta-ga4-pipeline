import { QueryClient } from "@tanstack/react-query";
import { act, screen } from "@testing-library/react";
import { afterEach, beforeEach, expect, test, vi } from "vitest";
import { applyEvent, useLiveUpdates, waitBefore } from "../live";
import type { OrderPage } from "../types";
import { show, summary } from "./helpers";

test("waiting grows, has a limit, and is never the same for everyone", () => {
  expect([0, 1, 2, 10].map((n) => waitBefore(n, 1))).toEqual([1000, 2000, 4000, 30_000]);
  expect(waitBefore(3, 0)).toBe(4000);
});

test("an event changes the row that is already on the screen, once", () => {
  const client = new QueryClient();
  client.setQueryData(["orders", {}], { items: [summary(1), summary(2)], next_cursor: null });
  const event = { id: 9, type: "order.picking", order_id: 2, data: { status: "picking" }, actor: "arjun", created_at: "" };
  applyEvent(client, event);
  applyEvent(client, event); // delivered twice
  expect(client.getQueryData<OrderPage>(["orders", {}])!.items.map((o) => o.status)).toEqual(["paid", "picking"]);
  expect(client.getQueryData(["events"])).toEqual([event]);
});

class FakeSocket {
  static all: FakeSocket[] = [];
  sent: any[] = [];
  onopen?: () => void;
  onmessage?: (e: { data: string }) => void;
  onclose?: () => void;
  constructor(readonly url: string) {
    FakeSocket.all.push(this);
  }
  send = (text: string) => this.sent.push(JSON.parse(text));
  close = () => {};
  says = (message: unknown) => this.onmessage?.({ data: JSON.stringify(message) });
}

beforeEach(() => {
  FakeSocket.all = [];
  vi.stubGlobal("WebSocket", FakeSocket);
  vi.useFakeTimers();
});
afterEach(() => vi.useRealTimers());

const Probe = () => <p>{useLiveUpdates("secret-token")}</p>;

test("reconnects after a break and asks only for what it missed", () => {
  show(<Probe />);
  const first = FakeSocket.all[0]!;
  expect(first.url).not.toContain("secret-token"); // addresses end up in log files
  act(() => {
    first.onopen?.();
    first.says({ type: "ready", last_id: 40, reset: true });
    first.says({ id: 41, type: "order.paid", order_id: 1, data: { status: "paid" }, created_at: "" });
  });
  expect(first.sent).toEqual([{ token: "secret-token", after: 0 }]);
  expect(screen.getByText("live")).toBeTruthy();

  act(() => first.onclose?.());
  expect(screen.getByText("offline")).toBeTruthy();
  act(() => vi.advanceTimersByTime(1100));
  const second = FakeSocket.all[1]!;
  act(() => second.onopen?.());
  expect(second.sent[0].after).toBe(41);
});
