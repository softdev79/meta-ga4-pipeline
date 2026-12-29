import { useMutation, useQuery } from "@tanstack/react-query";
import { useEffect, useRef, useState } from "react";
import { request } from "../api";
import { ErrorNote } from "../components/shared";

interface Citation {
  title: string;
  section: string;
  quote: string;
}
interface Reply {
  text: string;
  citations: Citation[];
  steps?: { tool: string; summary: string }[];
  pending?: boolean;
  trace_id?: string;
}
interface Turn {
  question: string;
  reply?: Reply;
}

const SUGGESTIONS = ["How many days does a customer have to return shoes?", "Can we refund a delivery that came two days late?", "What does the warranty on a power bank cover?"];

/** The agent (Module 6) can look things up and act. The copilot (Module 5) can only read policies. Use the best one that is running. */
async function findService(): Promise<"agent" | "copilot"> {
  for (const name of ["agent", "copilot"] as const) {
    try {
      const health = await request<{ status: string }>(`/${name}/health`);
      if (health.status === "ok") return name;
    } catch {
      /* not running; try the next one */
    }
  }
  throw new Error("not connected");
}

export function Copilot() {
  const service = useQuery({ queryKey: ["assistant"], queryFn: findService, retry: false, refetchInterval: 15_000 });
  const [turns, setTurns] = useState<Turn[]>([]);
  const [thread, setThread] = useState<string>();
  const end = useRef<HTMLDivElement>(null);
  // Keep the newest answer in view. The braces matter: without them the effect returns what scrollIntoView returns, which is a
  // promise in new browsers, and React takes a returned value for a clean-up function and crashes.
  useEffect(() => {
    end.current?.scrollIntoView?.({ behavior: "smooth", block: "end" });
  }, [turns]);

  const ask = useMutation({
    mutationFn: async (question: string): Promise<Reply> => {
      if (service.data === "agent") {
        const a = await request<{ thread_id: string; reply: string; citations?: Citation[]; steps: Reply["steps"]; pending_approval: unknown }>("/agent/chat", {
          message: question,
          thread_id: thread ?? null,
        });
        setThread(a.thread_id);
        return { text: a.reply, citations: a.citations ?? [], steps: a.steps, pending: a.pending_approval !== null };
      }
      const c = await request<{ answer: string; citations: Citation[]; trace_id: string }>("/copilot/ask", { question });
      return { text: c.answer, citations: c.citations, trace_id: c.trace_id };
    },
    onMutate: (question) => setTurns((old) => [...old, { question }]),
    onSuccess: (reply) => setTurns((old) => [...old.slice(0, -1), { ...old.at(-1)!, reply }]),
  });

  if (service.isError)
    return (
      <>
        <h1>Copilot</h1>
        <div className="card notyet">
          <h2>Not connected yet</h2>
          <p>
            You build this in Module 5. Once the copilot service runs on port 8100, this page starts working by itself: it checks every 15 seconds.
          </p>
        </div>
      </>
    );

  return (
    <>
      <h1>Copilot</h1>
      <div className="chat">
        {turns.length === 0 && (
          <div className="suggestions">
            <p>Ask about policies{service.data === "agent" && ", orders and refunds"}. Every answer shows where it comes from.</p>
            {SUGGESTIONS.map((s) => (
              <button key={s} onClick={() => ask.mutate(s)}>
                {s}
              </button>
            ))}
          </div>
        )}
        <ol aria-live="polite">
          {turns.map((turn, i) => (
            <li key={i}>
              <p className="question">{turn.question}</p>
              {turn.reply ? <Answer reply={turn.reply} /> : <p className="thinking">{ask.isError ? "No answer." : "Looking it up"}</p>}
            </li>
          ))}
        </ol>
        <div ref={end} className="end" />
        <ErrorNote error={ask.error} />
        <form
          action={(form) => {
            const question = String(form.get("question")).trim();
            if (question) ask.mutate(question);
          }}
        >
          <input name="question" aria-label="Your question" placeholder="Type a question from a customer" maxLength={1000} autoComplete="off" />
          <button className="primary" disabled={ask.isPending || service.isPending}>
            Ask
          </button>
        </form>
      </div>
    </>
  );
}

function Answer({ reply }: { reply: Reply }) {
  const [thanked, setThanked] = useState(false);
  const rate = (helpful: boolean) => {
    setThanked(true);
    void request("/copilot/feedback", { trace_id: reply.trace_id, helpful }).catch(() => {});
  };
  return (
    <div className="answer">
      <p>{reply.text}</p>
      {reply.steps && reply.steps.length > 0 && (
        <ul className="steps">
          {reply.steps.map((step, i) => (
            <li key={i}>
              <code>{step.tool}</code> {step.summary}
            </li>
          ))}
        </ul>
      )}
      {reply.pending && (
        <p className="hint">
          A person has to approve this first. See <a href="#approvals">Approvals</a>.
        </p>
      )}
      {reply.citations.map((c, i) => (
        <details key={i}>
          <summary>
            {c.title}, {c.section}
          </summary>
          <blockquote>{c.quote}</blockquote>
        </details>
      ))}
      {reply.trace_id &&
        (thanked ? (
          <p className="hint">Thank you. This goes into the weekly quality review.</p>
        ) : (
          <p className="rate">
            Helpful?
            <button onClick={() => rate(true)}>Yes</button>
            <button onClick={() => rate(false)}>No</button>
          </p>
        ))}
    </div>
  );
}
