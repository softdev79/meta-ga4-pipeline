import { useMutation } from "@tanstack/react-query";
import { signIn } from "../api";
import { ErrorNote } from "../components/shared";
import type { Session } from "../types";

export function Login({ onDone }: { onDone: (session: Session) => void }) {
  const login = useMutation({
    mutationFn: (form: FormData) => signIn(String(form.get("username")), String(form.get("password"))),
    onSuccess: onDone,
  });
  return (
    <main className="login">
      <form action={(form) => login.mutate(form)}>
        <img src="/icon.svg" alt="" width="44" height="44" />
        <h1>Meridian Ops</h1>
        <p>Orders, stock and support in one place.</p>
        <label>
          Username
          <input name="username" autoComplete="username" autoFocus required />
        </label>
        <label>
          Password
          <input name="password" type="password" autoComplete="current-password" required />
        </label>
        <ErrorNote error={login.error} />
        <button className="primary" disabled={login.isPending}>
          {login.isPending ? "Signing in" : "Sign in"}
        </button>
      </form>
    </main>
  );
}
