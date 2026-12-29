// The shapes the backend sends. Compare with app/schemas.py in Module 3: these two files are a contract.

export const STATUSES = ["placed", "paid", "picking", "packed", "shipped", "delivered", "cancelled", "returned"] as const;
export type Status = (typeof STATUSES)[number];
export const WAREHOUSES = ["BLR", "BHI", "GGN"] as const;
export type Role = "ops" | "support" | "manager" | "service";

export interface Session {
  access_token: string;
  username: string;
  full_name: string;
  role: Role;
}

export interface OrderSummary {
  id: number;
  status: Status;
  customer_id: number;
  city: string;
  warehouse: string;
  payment_method: string;
  total_paise: number;
  item_count: number;
  version: number;
  created_at: string;
  updated_at: string;
}

export interface OrderEvent {
  id: number;
  type: string;
  order_id: number | null;
  data: Record<string, unknown>;
  actor: string;
  created_at: string;
}

export interface Order extends OrderSummary {
  lines: { line_no: number; sku: string; name: string; quantity: number; unit_price_paise: number; discount_pct: number }[];
  timeline: OrderEvent[];
  refunds: { id: number; amount_paise: number; reason: string; status: string; approved_by: string | null }[];
  paid_paise: number;
  allowed_moves: Status[];
}

export interface OrderPage {
  items: OrderSummary[];
  next_cursor: string | null;
}

export interface StockRow {
  warehouse: string;
  sku: string;
  name: string;
  on_hand: number;
  reserved: number;
  available: number;
  reorder_level: number;
  low: boolean;
  for_sale: boolean;
}

export interface Kpis {
  orders_24h: number;
  value_24h_paise: number;
  late_orders: number;
  low_stock_items: number;
  pending_refunds: number;
  by_status: Partial<Record<Status, number>>;
}
