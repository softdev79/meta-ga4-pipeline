import { useQuery } from "@tanstack/react-query";
import { api } from "../api";
import { Empty, ErrorNote, Loading } from "../components/shared";
import { ago, describe, shortMoney } from "../format";
import { STATUSES } from "../types";

const OPEN = STATUSES.slice(0, 5); // the steps somebody still has to work on

export function Overview() {
  const kpis = useQuery({ queryKey: ["kpis"], queryFn: api.kpis, refetchInterval: 60_000 });
  const events = useQuery({ queryKey: ["events"], queryFn: api.events });
  if (kpis.isPending) return <Loading />;
  if (!kpis.data) return <ErrorNote error={kpis.error} />;
  const k = kpis.data;
  const most = Math.max(1, ...OPEN.map((s) => k.by_status[s] ?? 0));

  return (
    <>
      <h1>Today at Meridian</h1>
      <section className="tiles" aria-label="Key numbers">
        <Tile label="Orders, last 24 h" value={k.orders_24h.toLocaleString("en-IN")} />
        <Tile label="Order value, last 24 h" value={shortMoney(k.value_24h_paise)} />
        <Tile label="Late orders" value={k.late_orders.toLocaleString("en-IN")} href="#orders?status=paid" alert={k.late_orders > 0} />
        <Tile label="Items low on stock" value={k.low_stock_items.toLocaleString("en-IN")} href="#stock?low=1" alert={k.low_stock_items > 0} />
        <Tile label="Refunds waiting" value={k.pending_refunds.toLocaleString("en-IN")} />
      </section>
      <div className="columns">
        <section className="card">
          <h2>Where the open orders are</h2>
          <ul className="flow">
            {OPEN.map((status) => (
              <li key={status}>
                <a href={`#orders?status=${status}`}>
                  <span className="name">{status}</span>
                  <span className="track">
                    <span style={{ width: `${((k.by_status[status] ?? 0) / most) * 100}%` }} />
                  </span>
                  <strong>{(k.by_status[status] ?? 0).toLocaleString("en-IN")}</strong>
                </a>
              </li>
            ))}
          </ul>
        </section>
        <section className="card">
          <h2>Happening now</h2>
          <ErrorNote error={events.error} />
          {events.data?.length === 0 && <Empty>Quiet so far. Run the simulator to see life here.</Empty>}
          <ol className="feed" aria-live="polite">
            {events.data?.slice(0, 12).map((event) => (
              <li key={event.id}>
                {event.order_id ? <a href={`#orders?open=${event.order_id}`}>{describe(event)}</a> : describe(event)}
                <time dateTime={event.created_at}>{ago(event.created_at)}</time>
              </li>
            ))}
          </ol>
        </section>
      </div>
    </>
  );
}

function Tile({ label, value, href, alert }: { label: string; value: string; href?: string; alert?: boolean }) {
  const inside = (
    <>
      <span>{label}</span>
      <strong>{value}</strong>
      {alert && <em>needs attention</em>}
    </>
  );
  return href ? (
    <a className={`tile ${alert ? "alert" : ""}`} href={href}>
      {inside}
    </a>
  ) : (
    <div className="tile">{inside}</div>
  );
}
