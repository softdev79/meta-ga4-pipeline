import { screen } from "@testing-library/react";
import userEvent from "@testing-library/user-event";
import { expect, test } from "vitest";
import { currentSession, signIn, whenSignedOut, api } from "../api";
import { Approvals } from "../pages/Approvals";
import { Copilot } from "../pages/Copilot";
import { Login } from "../pages/Login";
import { Stock } from "../pages/Stock";
import { fakeBackend, problem, show } from "./helpers";

const session = { access_token: "abc", username: "arjun", full_name: "Arjun Mehta", role: "ops" };

test("a wrong password shows the reason and keeps you on the page", async () => {
  fakeBackend({ "/api/auth/login": () => problem(401, "login_failed", "Wrong username or password.") });
  show(<Login onDone={() => { throw new Error("must not happen"); }} />);
  await userEvent.type(screen.getByLabelText("Username"), "arjun");
  await userEvent.type(screen.getByLabelText("Password"), "nope");
  await userEvent.click(screen.getByRole("button", { name: "Sign in" }));
  expect((await screen.findByRole("alert")).textContent).toBe("Wrong username or password.");
});

test("when the token runs out, you are signed out", async () => {
  fakeBackend({ "/api/auth/login": () => session, "/api/ops/kpis": () => problem(401, "token_expired", "Please log in again.") });
  await signIn("arjun", "x");
  let told = false;
  whenSignedOut(() => (told = true));
  await expect(api.kpis()).rejects.toMatchObject({ code: "token_expired" });
  expect([currentSession(), sessionStorage.length, told]).toEqual([null, 0, true]);
});

test("a stock count is sent as a difference", async () => {
  const row = { warehouse: "BLR", sku: "A1", name: "Wall Clock", on_hand: 40, reserved: 5, available: 35, reorder_level: 20, low: false, for_sale: true };
  const calls = fakeBackend({ "/api/stock": () => [row], "/api/stock/adjust": () => row });
  show(<Stock params={new URLSearchParams()} role="ops" />);
  await userEvent.click(await screen.findByRole("button", { name: "Update count" }));
  const counted = screen.getByLabelText("Counted");
  await userEvent.clear(counted);
  await userEvent.type(counted, "37");
  await userEvent.type(screen.getByLabelText("Reason"), "weekly count");
  await userEvent.click(screen.getByRole("button", { name: "Save" }));
  expect(calls.find((c) => c.path === "/api/stock/adjust")!.body).toEqual({ warehouse: "BLR", sku: "A1", change: -3, reason: "weekly count" });
});

test("support cannot correct stock", async () => {
  fakeBackend({ "/api/stock": () => [{ warehouse: "BLR", sku: "A1", name: "Wall Clock", on_hand: 1, reserved: 0, available: 1, low: true }] });
  show(<Stock params={new URLSearchParams("low=1")} role="support" />);
  await screen.findByText("running low");
  expect(screen.queryByRole("button", { name: "Update count" })).toBeNull();
});

test("the copilot page waits politely until Module 5 exists, then answers with sources", async () => {
  fakeBackend({});
  const { unmount } = show(<Copilot />);
  await screen.findByText("Not connected yet");
  unmount();
  fakeBackend({
    "/copilot/health": () => ({ status: "ok" }),
    "/copilot/ask": (body) => ({ answer: `You asked: ${body.question}`, trace_id: "t1", citations: [{ title: "Returns policy", section: "2.1", quote: "15 days" }] }),
  });
  show(<Copilot />);
  await userEvent.click(await screen.findByRole("button", { name: /return shoes/ }));
  await screen.findByText(/You asked/);
  await screen.findByText("Returns policy, 2.1");
});

test("only support and managers may approve", async () => {
  const approval = { id: "a1", order_id: 5, amount_paise: 50_000, reason: "Late", evidence: ["Two days late"], policy: "Late delivery rule", requested_at: new Date().toISOString() };
  const calls = fakeBackend({ "/agent/approvals": () => [approval], "/agent/approvals/a1": () => ({}) });
  const { unmount } = show(<Approvals params={new URLSearchParams()} role="ops" />);
  await screen.findByText("Support or a manager decides this.");
  unmount();
  show(<Approvals params={new URLSearchParams()} role="manager" />);
  await userEvent.click(await screen.findByRole("button", { name: "Approve refund" }));
  expect(calls.find((c) => c.path.endsWith("/a1"))!.body).toEqual({ decision: "approve" });
});
