import { useMutation, useQuery, useQueryClient } from "@tanstack/react-query";
import { useDeferredValue, useState } from "react";
import { api } from "../api";
import { Empty, ErrorNote, Loading, type PageProps } from "../components/shared";
import { WAREHOUSES, type StockRow } from "../types";

export function Stock({ params, role }: PageProps) {
  const [warehouse, setWarehouse] = useState("");
  const [low, setLow] = useState(params.has("low"));
  const [text, setText] = useState("");
  const [editing, setEditing] = useState<StockRow | null>(null);
  const q = useDeferredValue(text); // typing stays smooth; the search follows a moment later
  const stock = useQuery({ queryKey: ["stock", { warehouse, low, q }], queryFn: () => api.stock({ warehouse, low, q }), placeholderData: (old) => old });
  const mayAdjust = role === "ops" || role === "manager";

  return (
    <>
      <h1>Stock</h1>
      <div className="filters">
        <label>
          Search
          <input type="search" value={text} onChange={(e) => setText(e.target.value)} placeholder="Name or code" />
        </label>
        <label>
          Warehouse
          <select value={warehouse} onChange={(e) => setWarehouse(e.target.value)}>
            <option value="">All</option>
            {WAREHOUSES.map((w) => (
              <option key={w}>{w}</option>
            ))}
          </select>
        </label>
        <label className="check">
          <input type="checkbox" checked={low} onChange={(e) => setLow(e.target.checked)} /> Only items running low
        </label>
      </div>
      <ErrorNote error={stock.error} />
      {stock.isPending && <Loading rows={12} />}
      {stock.data?.length === 0 && <Empty>Nothing matches.</Empty>}
      {stock.data && stock.data.length > 0 && (
        <div className="table">
          <table>
            <thead>
              <tr>
                <th>Item</th>
                <th>Warehouse</th>
                <th className="number">On the shelf</th>
                <th className="number">Promised</th>
                <th className="number">Free to sell</th>
                <th aria-label="Notes" />
                {mayAdjust && <th aria-label="Actions" />}
              </tr>
            </thead>
            <tbody>
              {stock.data.map((row) => (
                <tr key={row.warehouse + row.sku}>
                  <td>
                    {row.name} <small>{row.sku}</small>
                  </td>
                  <td>{row.warehouse}</td>
                  <td className="number">{row.on_hand}</td>
                  <td className="number">{row.reserved}</td>
                  <td className="number">
                    <strong>{row.available}</strong>
                  </td>
                  <td>{row.low && <span className="pill low">{row.available === 0 ? "sold out" : "running low"}</span>}</td>
                  {mayAdjust && (
                    <td>
                      <button onClick={() => setEditing(row)}>Update count</button>
                    </td>
                  )}
                </tr>
              ))}
            </tbody>
          </table>
        </div>
      )}
      {editing && <AdjustForm key={editing.sku} row={editing} onDone={() => setEditing(null)} />}
    </>
  );
}

function AdjustForm({ row, onDone }: { row: StockRow; onDone: () => void }) {
  const client = useQueryClient();
  const adjust = useMutation({
    mutationFn: (form: FormData) => api.adjust(row, Number(form.get("counted")) - row.on_hand, String(form.get("reason"))),
    onSuccess: () => {
      void client.invalidateQueries({ queryKey: ["stock"] });
      onDone();
    },
  });
  return (
    <form className="card adjust" action={(form) => adjust.mutate(form)} aria-label="Correct the stock">
      <h2>
        {row.name}, {row.warehouse}
      </h2>
      <p className="hint">The system says {row.on_hand}. What did you count?</p>
      <label>
        Counted
        <input name="counted" type="number" min={0} defaultValue={row.on_hand} required autoFocus />
      </label>
      <label>
        Reason
        <input name="reason" minLength={3} placeholder="Weekly count" required />
      </label>
      <ErrorNote error={adjust.error} />
      <button className="primary" disabled={adjust.isPending}>
        Save
      </button>
      <button type="button" onClick={onDone}>
        Cancel
      </button>
    </form>
  );
}
