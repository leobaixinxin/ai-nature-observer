import Link from "next/link";

import { LogoutButton } from "../logout-button";
import type { Observation, Plant } from "../../lib/api-client";

type PlantDetailProps = {
  plant: Plant;
  observations: Observation[];
  username: string;
  historyUnavailable?: boolean;
};

function formatObservedAt(value: string): string {
  return `${new Date(value).toLocaleString("en-US", {
    timeZone: "UTC",
    dateStyle: "medium",
    timeStyle: "short",
  })} UTC`;
}

export function PlantDetail({ plant, observations, username, historyUnavailable = false }: PlantDetailProps) {
  return (
    <main className="min-h-screen bg-gradient-to-br from-forest-50 via-white to-emerald-50 px-6 py-10 sm:px-10">
      <div className="mx-auto max-w-5xl">
        <div className="mb-8 flex items-center justify-between gap-4">
          <nav aria-label="Breadcrumb" className="flex items-center gap-3 text-sm">
            <Link className="font-semibold text-forest-700 hover:underline" href="/plants">Plants</Link>
            <span aria-hidden="true" className="text-slate-400">/</span>
            <span className="text-slate-600">{plant.name}</span>
          </nav>
          <LogoutButton username={username} />
        </div>

        <section className="rounded-2xl border border-slate-200 bg-white p-6 shadow-sm sm:p-8">
          <div className="flex flex-wrap items-start justify-between gap-4">
            <div>
              <h1 className="text-4xl font-semibold tracking-tight text-forest-700">{plant.name}</h1>
              {plant.archived_at && <span className="mt-3 inline-block rounded-full bg-slate-100 px-3 py-1 text-xs font-medium text-slate-600">Archived</span>}
            </div>
            {!plant.archived_at && (
              <Link className="rounded-full bg-forest-600 px-5 py-2.5 text-sm font-semibold text-white hover:bg-forest-700" href={`/observations?plant_id=${plant.id}`}>
                New observation
              </Link>
            )}
          </div>
          <dl className="mt-7 grid gap-5 border-t border-slate-100 pt-6 sm:grid-cols-2">
            <div>
              <dt className="text-sm font-medium text-slate-500">Confirmed species</dt>
              <dd className="mt-1 text-slate-900">{plant.species || "Not recorded"}</dd>
            </div>
            <div>
              <dt className="text-sm font-medium text-slate-500">Description</dt>
              <dd className="mt-1 whitespace-pre-wrap text-slate-900">{plant.description || "No description added."}</dd>
            </div>
          </dl>
        </section>

        <section aria-labelledby="recent-observations" className="mt-8">
          <div className="flex flex-wrap items-center justify-between gap-3">
            <h2 className="text-2xl font-semibold text-slate-900" id="recent-observations">Recent observations</h2>
            <Link className="text-sm font-semibold text-forest-700 underline" href="/observations">All observations</Link>
          </div>

          {historyUnavailable ? (
            <p className="mt-5 rounded-2xl border border-amber-200 bg-amber-50 p-6 text-amber-900" role="alert">
              Observation history is temporarily unavailable.
            </p>
          ) : observations.length === 0 ? (
            <p className="mt-5 rounded-2xl border border-dashed border-slate-300 p-8 text-center text-slate-500">
              No observations for this plant yet.
            </p>
          ) : (
            <ol className="mt-5 grid gap-4">
              {observations.map((observation) => (
                <li className="rounded-2xl border border-slate-200 bg-white p-5 shadow-sm" key={observation.id}>
                  <div className="flex flex-wrap items-center gap-x-3 gap-y-1 text-sm text-slate-500">
                    <Link className="font-medium text-forest-700 underline" href={`/observations/${observation.id}`}>
                      <time dateTime={observation.observed_at}>{formatObservedAt(observation.observed_at)}</time>
                    </Link>
                    <span aria-hidden="true">·</span>
                    <span>{observation.source}</span>
                  </div>
                  <p className="mt-3 whitespace-pre-wrap text-slate-700">{observation.note || "No note added."}</p>
                </li>
              ))}
            </ol>
          )}
        </section>
      </div>
    </main>
  );
}
