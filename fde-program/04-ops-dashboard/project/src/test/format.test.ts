import { expect, test } from "vitest";
import { ago, describe as sentence, money, shortMoney } from "../format";

const event = (type: string, data = {}, order_id: number | null = 5) => ({ id: 1, type, order_id, data, actor: "x", created_at: "" });

test("money uses the Indian way of grouping", () => {
  expect(money(12_345_678_90)).toBe("₹1,23,45,678.90");
  expect(money(5)).toBe("₹0.05");
  expect(shortMoney(2_50_00_000_00)).toBe("₹25Cr".replace("25", "2.5"));
});

test("time ago", () => {
  const now = Date.parse("2026-11-27T12:00:00Z");
  expect(ago("2026-11-27T11:59:30Z", now)).toBe("just now");
  expect(ago("2026-11-27T11:15:00Z", now)).toBe("45 min ago");
  expect(ago("2026-11-27T07:00:00Z", now)).toBe("5 h ago");
  expect(ago("2026-11-20T12:00:00Z", now)).toBe("7 d ago");
  expect(ago("2026-11-27T12:00:05Z", now)).toBe("just now"); // the server clock may be a little ahead
});

test("events become sentences", () => {
  expect(sentence(event("order.placed", { total_paise: 129_900 }))).toBe("Order 5 placed, ₹1,299.00");
  expect(sentence(event("order.shipped"))).toBe("Order 5 is now shipped");
  expect(sentence(event("stock.low", { sku: "A", warehouse: "BLR", available: 3 }, null))).toBe("A is running low in BLR (3 left)");
  expect(sentence(event("something.new", {}, null))).toBe("something.new"); // never crash on an event we do not know yet
});
