import { useQueryClient, type QueryClient } from "@tanstack/react-query";
import { useEffect, useState } from "react";
import type { OrderEvent, OrderPage, Status } from "./types";
import { STATUSES } from "./types";

export type Connection = "connecting" | "live" | "offline";

/** Wait 1s, 2s, 4s ... up to 30s, minus a random part, so a thousand dashboards do not all come back at once. */
export function waitBefore(attempt: number, random = Math.random()): number {
  const most = Math.min(30_000, 1000 * 2 ** attempt);
  return most / 2 + (most / 2) * random;
}

/** Put one event into what is already on the screen, then ask the server for the full truth. */
export function applyEvent(client: QueryClient, event: OrderEvent) {
  client.setQueryData<OrderEvent[]>(["events"], (old = []) => (old.some((e) => e.id === event.id) ? old : [event, ...old].slice(0, 30)));
  const status = event.data.status as Status | undefined;
  if (event.order_id && status && STATUSES.includes(status)) {
    client.setQueriesData<OrderPage>({ queryKey: ["orders"] }, (page) =>
      page && { ...page, items: page.items.map((o) => (o.id === event.order_id ? { ...o, status } : o)) },
    );
  }
}

/** Keeps one WebSocket open for the whole app, reconnects by itself, and asks for whatever it missed. */
export function useLiveUpdates(token: string | undefined): Connection {
  const client = useQueryClient();
  const [state, setState] = useState<Connection>("connecting");

  useEffect(() => {
    if (!token) return;
    let socket: WebSocket | undefined;
    let last = 0;
    let attempt = 0;
    let stopped = false;
    let timer: ReturnType<typeof setTimeout> | undefined;
    let refresh: ReturnType<typeof setTimeout> | undefined;

    // A busy minute brings hundreds of events. Refresh the lists at most once a second, not once per event.
    const refreshSoon = () => {
      refresh ??= setTimeout(() => {
        refresh = undefined;
        for (const key of ["kpis", "orders", "order", "stock"]) void client.invalidateQueries({ queryKey: [key] });
      }, 1000);
    };

    const connect = () => {
      const url = `${location.protocol === "https:" ? "wss" : "ws"}://${location.host}/api/ws`;
      socket = new WebSocket(url);
      socket.onopen = () => socket?.send(JSON.stringify({ token, after: last }));
      socket.onmessage = ({ data }) => {
        const message = JSON.parse(data);
        if (message.type === "ready") {
          attempt = 0;
          setState("live");
          if (message.reset) {
            last = message.last_id;
            void client.invalidateQueries();
          }
          return;
        }
        last = Math.max(last, message.id);
        applyEvent(client, message);
        refreshSoon();
      };
      socket.onclose = () => {
        if (stopped) return;
        setState("offline");
        timer = setTimeout(connect, waitBefore(attempt++));
      };
    };
    connect();
    return () => {
      stopped = true;
      clearTimeout(timer);
      clearTimeout(refresh);
      socket?.close();
    };
  }, [token, client]);

  return state;
}
