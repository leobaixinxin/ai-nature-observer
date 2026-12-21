"use client";

import Link from "next/link";

export default function ObservationDetailError({ reset }: { reset: () => void }) {
  return (
    <main className="min-h-screen bg-forest-50 px-6 py-16">
      <div className="mx-auto max-w-2xl rounded-2xl border border-red-200 bg-white p-8">
        <h1 className="text-2xl font-semibold text-slate-900">Unable to load this observation</h1>
        <p className="mt-3 text-slate-600">The observation details are temporarily unavailable.</p>
        <div className="mt-6 flex gap-5 text-sm font-semibold text-forest-700">
          <button className="underline" onClick={reset} type="button">Try again</button>
          <Link className="underline" href="/observations">Back to observations</Link>
        </div>
      </div>
    </main>
  );
}
