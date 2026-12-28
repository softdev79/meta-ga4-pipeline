import { useQueryClient } from "@tanstack/react-query";
import { useEffect, useState } from "react";
import { currentSession, signOut, whenSignedOut } from "./api";
import { useLiveUpdates } from "./live";
import { Approvals } from "./pages/Approvals";
import { Copilot } from "./pages/Copilot";
import { Login } from "./pages/Login";
import { Orders } from "./pages/Orders";
import { Overview } from "./pages/Overview";
import { Stock } from "./pages/Stock";

const PAGES = { overview: Overview, orders: Orders, stock: Stock, copilot: Copilot, approvals: Approvals };
type Page = keyof typeof PAGES;
const LABELS: Record<Page, string> = { overview: "Overview", orders: "Orders", stock: "Stock", copilot: "Copilot", approvals: "Approvals" };
const CONNECTION = { live: "Live", connecting: "Connecting", offline: "Reconnecting" };

/** The page lives in the address (#orders?status=paid), so reload, back button and shared links all work. */
function useRoute(): [Page, URLSearchParams] {
  const [hash, setHash] = useState(location.hash);
  useEffect(() => {
    const update = () => setHash(location.hash);
    addEventListener("hashchange", update);
    return () => removeEventListener("hashchange", update);
  }, []);
  const [name = "", search] = hash.slice(1).split("?");
  return [name in PAGES ? (name as Page) : "overview", new URLSearchParams(search)];
}

export function App() {
  const [session, setSession] = useState(currentSession());
  const client = useQueryClient();
  const connection = useLiveUpdates(session?.access_token);
  const [page, params] = useRoute();

  useEffect(() => {
    whenSignedOut(() => {
      client.clear(); // the next person at this computer must not see the last person's data
      setSession(null);
    });
  }, [client]);

  if (!session) return <Login onDone={setSession} />;
  const Current = PAGES[page];
  return (
    <>
      <header className="bar">
        <a className="brand" href="#overview">
          <img src="/icon.svg" alt="" width="28" height="28" />
          Meridian Ops
        </a>
        <nav aria-label="Main">
          {(Object.keys(PAGES) as Page[]).map((name) => (
            <a key={name} href={`#${name}`} aria-current={name === page ? "page" : undefined}>
              {LABELS[name]}
            </a>
          ))}
        </nav>
        <span className={`live ${connection}`} role="status">
          {CONNECTION[connection]}
        </span>
        <span className="who">
          {session.full_name} <small>{session.role}</small>
        </span>
        <button className="quiet" onClick={signOut}>
          Sign out
        </button>
      </header>
      <main>
        <Current params={params} role={session.role} />
      </main>
    </>
  );
}
