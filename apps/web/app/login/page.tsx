"use client";

import { useRouter } from "next/navigation";
import { FormEvent, useState } from "react";
import { z } from "zod";

import { loginUser, registerUser } from "../../lib/api-client";

const registerSchema = z.object({
  username: z.string().regex(/^[A-Za-z0-9_]{3,32}$/, "Use 3–32 letters, numbers, or underscores"),
  password: z.string().min(12, "Use at least 12 characters").max(128),
});

export default function LoginPage() {
  const router = useRouter();
  const [mode, setMode] = useState<"login" | "register">("login");
  const [username, setUsername] = useState("");
  const [password, setPassword] = useState("");
  const [error, setError] = useState<string | null>(null);
  const [busy, setBusy] = useState(false);

  async function submit(event: FormEvent<HTMLFormElement>) {
    event.preventDefault();
    setError(null);
    if (mode === "register") {
      const parsed = registerSchema.safeParse({ username, password });
      if (!parsed.success) {
        setError(parsed.error.issues[0]?.message ?? "Invalid account details");
        return;
      }
    }
    setBusy(true);
    try {
      if (mode === "register") await registerUser(username, password);
      else await loginUser(username, password);
      router.replace("/plants");
      router.refresh();
    } catch (reason) {
      setError(reason instanceof Error ? reason.message : "Unable to sign in");
    } finally {
      setBusy(false);
    }
  }

  return (
    <main className="flex min-h-screen items-center justify-center bg-gradient-to-br from-forest-50 via-white to-emerald-50 px-6 py-12">
      <div className="w-full max-w-md rounded-2xl border border-slate-200 bg-white p-8 shadow-sm">
        <p className="text-sm font-semibold uppercase tracking-[0.16em] text-forest-600">AI Nature Observer</p>
        <h1 className="mt-4 text-3xl font-semibold text-forest-700">{mode === "login" ? "Sign in" : "Create account"}</h1>
        <p className="mt-2 text-sm text-slate-600">Your plants, observations, and images stay in your account.</p>
        <form className="mt-7 grid gap-4" onSubmit={submit}>
          <label className="grid gap-2 text-sm font-medium text-slate-700">
            Username
            <input className="rounded-lg border border-slate-300 px-3 py-2" autoComplete="username" required value={username} onChange={(event) => setUsername(event.target.value)} />
          </label>
          <label className="grid gap-2 text-sm font-medium text-slate-700">
            Password
            <input className="rounded-lg border border-slate-300 px-3 py-2" type="password" autoComplete={mode === "register" ? "new-password" : "current-password"} required value={password} onChange={(event) => setPassword(event.target.value)} />
          </label>
          {error && <p className="rounded-lg bg-red-50 p-3 text-sm text-red-700" role="alert">{error}</p>}
          <button className="rounded-full bg-forest-600 px-5 py-2.5 text-sm font-semibold text-white disabled:opacity-50" disabled={busy} type="submit">
            {busy ? "Please wait…" : mode === "login" ? "Sign in" : "Create account"}
          </button>
        </form>
        <button className="mt-5 text-sm font-medium text-forest-700 underline" type="button" onClick={() => { setMode(mode === "login" ? "register" : "login"); setError(null); }}>
          {mode === "login" ? "Create an account" : "I already have an account"}
        </button>
      </div>
    </main>
  );
}
