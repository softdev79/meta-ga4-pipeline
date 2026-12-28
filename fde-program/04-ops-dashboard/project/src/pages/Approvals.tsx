import { useMutation, useQuery, useQueryClient } from "@tanstack/react-query";
import { request } from "../api";
import { Empty, ErrorNote, Loading, type PageProps } from "../components/shared";
import { ago, money } from "../format";

interface Approval {
  id: string;
  order_id: number;
  amount_paise: number;
  reason: string;
  evidence: string[];
  policy: string;
  requested_at: string;
}

export function Approvals({ role }: PageProps) {
  const client = useQueryClient();
  const waiting = useQuery({ queryKey: ["approvals"], queryFn: () => request<Approval[]>("/agent/approvals"), retry: false, refetchInterval: 10_000 });
  const decide = useMutation({
    mutationFn: ({ id, decision }: { id: string; decision: "approve" | "reject" }) => request(`/agent/approvals/${id}`, { decision }),
    onSettled: () => client.invalidateQueries({ queryKey: ["approvals"] }),
  });
  const mayDecide = role === "support" || role === "manager";

  return (
    <>
      <h1>Approvals</h1>
      {waiting.isPending && <Loading rows={4} />}
      {waiting.isError && (
        <div className="card notyet">
          <h2>Not connected yet</h2>
          <p>You build this in Module 6. The agent may prepare a refund, but it always stops here and waits for a person.</p>
        </div>
      )}
      {waiting.data?.length === 0 && <Empty>Nothing is waiting for a decision.</Empty>}
      <ErrorNote error={decide.error} />
      <ul className="approvals">
        {waiting.data?.map((a) => (
          <li key={a.id} className="card">
            <h2>
              Refund {money(a.amount_paise)} on order <a href={`#orders?open=${a.order_id}`}>{a.order_id}</a>
            </h2>
            <p>{a.reason}</p>
            <ul className="evidence">
              {a.evidence.map((fact) => (
                <li key={fact}>{fact}</li>
              ))}
            </ul>
            <p className="hint">
              {a.policy}. Asked {ago(a.requested_at)}.
            </p>
            {mayDecide ? (
              <div className="moves">
                <button className="primary" disabled={decide.isPending} onClick={() => decide.mutate({ id: a.id, decision: "approve" })}>
                  Approve refund
                </button>
                <button className="danger" disabled={decide.isPending} onClick={() => decide.mutate({ id: a.id, decision: "reject" })}>
                  Reject
                </button>
              </div>
            ) : (
              <p className="hint">Support or a manager decides this.</p>
            )}
          </li>
        ))}
      </ul>
    </>
  );
}
