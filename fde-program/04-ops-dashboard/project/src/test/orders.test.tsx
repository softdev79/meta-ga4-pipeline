import { screen, waitFor, within } from "@testing-library/react";
import userEvent from "@testing-library/user-event";
import { useSyncExternalStore } from "react";
import { expect, test } from "vitest";
import { Orders } from "../pages/Orders";
import { fakeBackend, order, problem, show, summary } from "./helpers";

// jsdom does not open <dialog> elements yet, so we give it the two methods we use.
HTMLDialogElement.prototype.showModal = function () { this.open = true; };
HTMLDialogElement.prototype.close = function () { this.open = false; this.dispatchEvent(new Event("close")); };

/** Like the real app: the page reads its filters from the address. */
function OrdersInApp() {
  const hash = useSyncExternalStore((f) => { addEventListener("hashchange", f); return () => removeEventListener("hashchange", f); }, () => location.hash);
  return <Orders params={new URLSearchParams(hash.split("?")[1])} role="ops" />;
}

test("filters go into the address and to the server", async () => {
  const calls = fakeBackend({ "/api/orders": () => ({ items: [summary(101)], next_cursor: null }) });
  show(<OrdersInApp />);
  await screen.findByText("101");
  await userEvent.click(screen.getByRole("button", { name: "packed" }));
  await waitFor(() => expect(calls.at(-1)!.path).toBe("/api/orders?status=packed&limit=25"));
  expect(location.hash).toBe("#orders?status=packed");
});

test("older and newer", async () => {
  fakeBackend({
    "/api/orders": (_, path) => (path.includes("cursor=90") ? { items: [summary(89)], next_cursor: null } : { items: [summary(90)], next_cursor: "90" }),
  });
  show(<OrdersInApp />);
  await screen.findByText("90");
  await userEvent.click(screen.getByRole("button", { name: "Older" }));
  await screen.findByText("89");
  expect(screen.getByRole<HTMLButtonElement>("button", { name: "Older" }).disabled).toBe(true);
  await userEvent.click(screen.getByRole("button", { name: "Newer" }));
  await screen.findByText("90");
});

test("moving an order sends the version we were looking at", async () => {
  location.hash = "#orders?open=101";
  const calls = fakeBackend({
    "/api/orders": () => ({ items: [summary(101)], next_cursor: null }),
    "/api/orders/101": () => order(101),
    "/api/orders/101/status": () => order(101, { status: "picking", version: 3, allowed_moves: ["packed"] }),
  });
  show(<OrdersInApp />);
  await userEvent.click(await screen.findByRole("button", { name: "Start picking" }));
  await screen.findByRole("button", { name: "Mark as packed" });
  expect(calls.find((c) => c.path.endsWith("/status"))!.body).toEqual({ to: "picking", expected_version: 2, note: null });
});

test("when someone else was faster, we say so and show the new facts", async () => {
  location.hash = "#orders?open=101";
  let current = order(101);
  fakeBackend({
    "/api/orders": () => ({ items: [], next_cursor: null }),
    "/api/orders/101": () => current,
    "/api/orders/101/status": () => {
      current = order(101, { status: "cancelled", version: 3, allowed_moves: [] });
      return problem(409, "order_changed", "Order 101 was changed by someone else (now 'cancelled').");
    },
  });
  show(<OrdersInApp />);
  await userEvent.click(await screen.findByRole("button", { name: "Start picking" }));
  expect((await screen.findByRole("alert")).textContent).toContain("changed by someone else");
  const drawer = screen.getByRole("dialog");
  await within(drawer).findByText("cancelled");
  expect(within(drawer).queryByRole("button", { name: "Start picking" })).toBeNull();
});
