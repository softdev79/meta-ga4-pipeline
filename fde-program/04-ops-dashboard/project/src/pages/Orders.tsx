import { keepPreviousData, useQuery } from "@tanstack/react-query";
import { useState } from "react";
import { api } from "../api";
import { OrderDrawer } from "../components/OrderDrawer";
import { Empty, ErrorNote, Loading, StatusPill, type PageProps } from "../components/shared";
import { ago, money } from "../format";
import { STATUSES, WAREHOUSES } from "../types";

export function Orders({ params }: PageProps) {
  const status = params.get("status") ?? "";
  const warehouse = params.get("warehouse") ?? "";
  const open = Number(params.get("open")) || null;
  const [cursors, setCursors] = useState<(string | null)[]>([null]); // one per page we have visited
  const cursor = cursors.at(-1) ?? null;

  const go = (change: Record<string, string>) => {
    const next = new URLSearchParams(params);
    for (const [key, value] of Object.entries(change)) value ? next.set(key, value) : next.delete(key);
    if (!("open" in change)) setCursors([null]);
    location.hash = `orders?${next}`;
  };

  const page = useQuery({
    queryKey: ["orders", { status, warehouse, cursor }],
    queryFn: () => api.orders({ status, warehouse, cursor }),
    placeholderData: keepPreviousData, // keep the old rows on screen while the next page loads: no flicker
  });

  return (
    <>
      <h1>Orders</h1>
      <div className="filters">
        <div className="chips" role="group" aria-label="Status">
          {["", ...STATUSES].map((s) => (
            <button key={s} aria-pressed={s === status} onClick={() => go({ status: s })}>
              {s || "all"}
            </button>
          ))}
        </div>
        <label>
          Warehouse
          <select value={warehouse} onChange={(e) => go({ warehouse: e.target.value })}>
            <option value="">All</option>
            {WAREHOUSES.map((w) => (
              <option key={w}>{w}</option>
            ))}
          </select>
        </label>
      </div>
      <ErrorNote error={page.error} />
      {page.isPending && <Loading rows={12} />}
      {page.data?.items.length === 0 && <Empty>No orders match these filters.</Empty>}
      {page.data && page.data.items.length > 0 && (
        <div className="table" data-stale={page.isPlaceholderData || undefined}>
          <table>
            <thead>
              <tr>
                <th>Order</th>
                <th>Placed</th>
                <th>City</th>
                <th>Warehouse</th>
                <th className="number">Items</th>
                <th className="number">Total</th>
                <th>Payment</th>
                <th>Status</th>
              </tr>
            </thead>
            <tbody>
              {page.data.items.map((order) => (
                <tr key={order.id} onClick={() => go({ open: String(order.id) })} data-open={order.id === open || undefined}>
                  <td>
                    <button className="link">{order.id}</button>
                  </td>
                  <td>{ago(order.created_at)}</td>
                  <td>{order.city}</td>
                  <td>{order.warehouse}</td>
                  <td className="number">{order.item_count}</td>
                  <td className="number">{money(order.total_paise)}</td>
                  <td>{order.payment_method === "cod" ? "cash" : order.payment_method}</td>
                  <td>
                    <StatusPill status={order.status} />
                  </td>
                </tr>
              ))}
            </tbody>
          </table>
        </div>
      )}
      <div className="pager">
        <button disabled={cursors.length === 1} onClick={() => setCursors(cursors.slice(0, -1))}>
          Newer
        </button>
        <button disabled={!page.data?.next_cursor} onClick={() => setCursors([...cursors, page.data!.next_cursor])}>
          Older
        </button>
      </div>
      {open && <OrderDrawer key={open} id={open} onClose={() => go({ open: "" })} />}
    </>
  );
}
