import type { OrderEvent } from "./types";

const rupees = new Intl.NumberFormat("en-IN", { style: "currency", currency: "INR", minimumFractionDigits: 2 });
const compact = new Intl.NumberFormat("en-IN", { style: "currency", currency: "INR", notation: "compact", maximumFractionDigits: 1 });

/** The backend counts in paise (whole numbers). Only here, at the very last moment, does it become rupees. */
export const money = (paise: number) => rupees.format(paise / 100);
export const shortMoney = (paise: number) => compact.format(paise / 100);

export function ago(iso: string, now = Date.now()): string {
  const seconds = Math.max(0, Math.round((now - Date.parse(iso)) / 1000));
  if (seconds < 60) return "just now";
  if (seconds < 3600) return `${Math.floor(seconds / 60)} min ago`;
  if (seconds < 86_400) return `${Math.floor(seconds / 3600)} h ago`;
  return `${Math.floor(seconds / 86_400)} d ago`;
}

export const dateTime = (iso: string) =>
  new Date(iso).toLocaleString("en-IN", { day: "numeric", month: "short", hour: "2-digit", minute: "2-digit" });

/** Turn an event into a sentence a warehouse manager would say. */
export function describe(event: OrderEvent): string {
  const { data } = event;
  const order = event.order_id ? `Order ${event.order_id}` : "";
  switch (event.type) {
    case "order.placed":
      return `${order} placed, ${money(Number(data.total_paise))}`;
    case "order.paid":
      return `${order} paid`;
    case "payment.failed":
      return `${order}: payment failed`;
    case "refund.requested":
      return `${order}: refund of ${money(Number(data.amount_paise))} requested`;
    case "refund.processed":
      return `${order}: refund of ${money(Number(data.amount_paise))} sent`;
    case "stock.low":
      return `${data.sku} is running low in ${data.warehouse} (${data.available} left)`;
    case "stock.adjusted":
      return `Stock corrected by ${Number(data.change) > 0 ? "+" : ""}${data.change}: ${data.reason}`;
    default:
      return event.type.startsWith("order.") ? `${order} is now ${event.type.slice(6)}` : event.type;
  }
}
