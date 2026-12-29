import type { ReactNode } from "react";
import type { Status } from "../types";

export interface PageProps {
  params: URLSearchParams;
  role: string;
}

/** Colour helps, but the word carries the meaning: about 1 in 12 men cannot tell red from green. */
export const StatusPill = ({ status }: { status: Status }) => <span className={`pill ${status}`}>{status}</span>;

export const ErrorNote = ({ error }: { error: unknown }) =>
  error ? (
    <p className="error" role="alert">
      {error instanceof Error ? error.message : "Something went wrong."}
    </p>
  ) : null;

export const Empty = ({ children }: { children: ReactNode }) => <p className="empty">{children}</p>;

/** Grey bars in the shape of the table, so nothing jumps when the data arrives. */
export const Loading = ({ rows = 8 }: { rows?: number }) => (
  <div className="loading" aria-busy="true" aria-label="Loading">
    {Array.from({ length: rows }, (_, i) => (
      <span key={i} />
    ))}
  </div>
);
