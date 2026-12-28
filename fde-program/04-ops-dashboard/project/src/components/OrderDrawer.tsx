import { useMutation, useQuery, useQueryClient } from "@tanstack/react-query";
import { useEffect, useRef } from "react";
import { api, Problem } from "../api";
import { dateTime, describe, money } from "../format";
import type { Status } from "../types";
import { ErrorNote, Loading, StatusPill } from "./shared";

const VERBS: Partial<Record<Status, string>> = {
  picking: "Start picking",
  packed: "Mark as packed",
  shipped: "Hand to courier",
  delivered: "Mark as delivered",
  cancelled: "Cancel order",
  returned: "Accept return",
};

export function OrderDrawer({ id, onClose }: { id: number; onClose: () => void }) {
  const client = useQueryClient();
  const dialog = useRef<HTMLDialogElement>(null);
  const order = useQuery({ queryKey: ["order", id], queryFn: () => api.order(id) });
  const move = useMutation({
    mutationFn: (to: Status) => api.move(order.data!, to),
    onSuccess: (fresh) => client.setQueryData(["order", id], fresh),
    // Somebody else was faster? Show their version, so the person can decide again with the facts.
    onError: (error) => error instanceof Problem && error.code === "order_changed" && order.refetch(),
    onSettled: () => {
      void client.invalidateQueries({ queryKey: ["orders"] });
      void client.invalidateQueries({ queryKey: ["kpis"] });
    },
  });

  useEffect(() => dialog.current?.showModal(), []); // the browser gives us Escape, focus trap and backdrop for free

  const o = order.data;
  return (
    <dialog ref={dialog} className="drawer" onClose={onClose} onClick={(e) => e.target === dialog.current && dialog.current.close()} aria-label={`Order ${id}`}>
      <div>
        <header>
          <h2>Order {id}</h2>
          {o && <StatusPill status={o.status} />}
          <button className="quiet" onClick={() => dialog.current?.close()} aria-label="Close">
            ✕
          </button>
        </header>
        <ErrorNote error={move.error ?? order.error} />
        {!o && order.isPending && <Loading />}
        {o && (
          <>
            <div className="moves">
              {o.allowed_moves.map((to) => (
                <button key={to} className={to === "cancelled" ? "danger" : "primary"} disabled={move.isPending} onClick={() => move.mutate(to)}>
                  {VERBS[to] ?? to}
                </button>
              ))}
              {o.allowed_moves.length === 0 && <p className="hint">There is nothing for you to do on this order right now.</p>}
            </div>
            <dl>
              <dt>Placed</dt>
              <dd>{dateTime(o.created_at)}</dd>
              <dt>Customer</dt>
              <dd>
                No. {o.customer_id}, {o.city}
              </dd>
              <dt>Warehouse</dt>
              <dd>{o.warehouse}</dd>
              <dt>Paid</dt>
              <dd>
                {o.payment_method === "cod" ? "Cash at the door" : `${money(o.paid_paise)} of ${money(o.total_paise)} by ${o.payment_method}`}
              </dd>
            </dl>
            <h3>Items</h3>
            <ul className="lines">
              {o.lines.map((line) => (
                <li key={line.line_no}>
                  <span>
                    {line.quantity} × {line.name} <small>{line.sku}</small>
                  </span>
                  <span>
                    {money(Math.round((line.unit_price_paise * line.quantity * (100 - line.discount_pct)) / 100))}
                    {line.discount_pct > 0 && <small> {line.discount_pct}% off</small>}
                  </span>
                </li>
              ))}
            </ul>
            {o.refunds.length > 0 && (
              <>
                <h3>Refunds</h3>
                <ul className="lines">
                  {o.refunds.map((refund) => (
                    <li key={refund.id}>
                      <span>
                        {refund.reason} <small>{refund.approved_by ? `approved by ${refund.approved_by}` : "automatic"}</small>
                      </span>
                      <span>
                        {money(refund.amount_paise)} <small>{refund.status}</small>
                      </span>
                    </li>
                  ))}
                </ul>
              </>
            )}
            <h3>History</h3>
            {o.timeline.length === 0 && <p className="hint">Imported from the old system, so there is no step-by-step history.</p>}
            <ol className="timeline">
              {o.timeline.map((event) => (
                <li key={event.id}>
                  {describe(event)}
                  <small>
                    {dateTime(event.created_at)}, {event.actor}
                    {event.data.note ? `: “${event.data.note}”` : ""}
                  </small>
                </li>
              ))}
            </ol>
          </>
        )}
      </div>
    </dialog>
  );
}
