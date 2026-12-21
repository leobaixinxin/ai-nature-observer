import Link from "next/link";

import { LogoutButton } from "../components/logout-button";
import { getObservations } from "../lib/api-client";
import { requireServerUser } from "../lib/server-auth";

export const dynamic = "force-dynamic";

export default async function DashboardPage() {
  const { cookieHeader, user } = await requireServerUser();
  let observationCount: number | null = null;
  try {
    observationCount = (await getObservations(undefined, undefined, cookieHeader)).length;
  } catch (error) {
    console.error("Unable to load dashboard observations", error);
  }

  const metrics = [
    {
      label: "Observations",
      value: observationCount === null ? "Unavailable" : String(observationCount),
      note: observationCount === null
        ? "Could not load records"
        : observationCount === 0
          ? "No records yet"
          : "Recorded observations",
    },
    { label: "Awaiting review", value: "—", note: "Available in a later phase" },
    { label: "Latest analysis", value: "—", note: "Available in a later phase" },
  ];

  return (
    <main className="min-h-screen bg-gradient-to-br from-forest-50 via-white to-emerald-50 px-6 py-10 sm:px-10">
      <div className="mx-auto max-w-6xl">
        <header className="flex flex-col gap-6 border-b border-forest-600/10 pb-8 sm:flex-row sm:items-end sm:justify-between">
          <div>
            <p className="mb-3 text-sm font-semibold uppercase tracking-[0.2em] text-forest-600">AI Nature Observer</p>
            <h1 className="text-4xl font-semibold tracking-tight text-forest-700 sm:text-5xl">Observe with evidence.</h1>
            <p className="mt-4 max-w-2xl text-base leading-7 text-slate-600">
              A reliable workspace for recording nature observations, reviewing AI hypotheses, and keeping human judgment traceable.
            </p>
          </div>
          <div className="flex flex-col items-start gap-5 sm:items-end">
            <LogoutButton username={user.username} />
            <Link className="rounded-full bg-forest-600 px-5 py-3 text-sm font-semibold text-white shadow-sm transition hover:bg-forest-700" href="/observations">
              Add observation and image
            </Link>
          </div>
        </header>

        <section aria-label="Observation metrics" className="mt-8 grid gap-4 md:grid-cols-3">
          {metrics.map((metric) => (
            <article className="rounded-2xl border border-slate-200 bg-white/80 p-6 shadow-sm" key={metric.label}>
              <p className="text-sm font-medium text-slate-500">{metric.label}</p>
              <p className="mt-4 text-3xl font-semibold text-slate-900">{metric.value}</p>
              <p className="mt-2 text-sm text-slate-500">{metric.note}</p>
            </article>
          ))}
        </section>

        <div className="mt-8 flex gap-4 text-sm font-semibold text-forest-600">
          <Link href="/plants">Manage plants →</Link>
          <Link href="/observations">View observations →</Link>
        </div>

        <section className="mt-8 rounded-2xl border border-dashed border-forest-600/30 bg-white/60 p-8">
          <p className="text-sm font-semibold uppercase tracking-[0.16em] text-forest-600">Image uploads</p>
          <h2 className="mt-3 text-2xl font-semibold text-slate-900">Add a photo to a plant observation.</h2>
          <p className="mt-3 max-w-2xl leading-7 text-slate-600">
            Select a plant, record when you observed it, and choose an image. Existing observations can receive more images from their detail page.
          </p>
          <Link className="mt-5 inline-block text-sm font-semibold text-forest-700 underline" href="/observations">Upload a plant image</Link>
        </section>
      </div>
    </main>
  );
}
