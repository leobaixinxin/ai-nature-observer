"use client";

import { useRouter } from "next/navigation";
import { useState } from "react";

import { logoutUser } from "../lib/api-client";

export function LogoutButton({ username }: { username: string | null }) {
  const router = useRouter();
  const [error, setError] = useState(false);

  async function logout() {
    try {
      await logoutUser();
      router.replace("/login");
      router.refresh();
    } catch {
      setError(true);
    }
  }

  return (
    <span className="inline-flex flex-col items-end gap-1">
      {username && <span className="text-sm text-slate-600">Signed in as <strong className="text-forest-700">{username}</strong></span>}
      <button className="text-sm font-medium text-slate-600 underline" onClick={() => void logout()} type="button">Sign out</button>
      {error && <span className="text-xs text-red-700" role="alert">Sign out failed</span>}
    </span>
  );
}
