const metrics = [
  { label: "Observations", value: "0", note: "No records yet" },
  { label: "Awaiting review", value: "0", note: "Human confirmation queue" },
  { label: "Latest analysis", value: "Ready", note: "Provider not configured" },
];

export default function DashboardPage() {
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
          <button className="rounded-full bg-forest-600 px-5 py-3 text-sm font-semibold text-white shadow-sm transition hover:bg-forest-700" type="button">
            New observation
          </button>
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

        <section className="mt-8 rounded-2xl border border-dashed border-forest-600/30 bg-white/60 p-8">
          <p className="text-sm font-semibold uppercase tracking-[0.16em] text-forest-600">Phase 0 foundation</p>
          <h2 className="mt-3 text-2xl font-semibold text-slate-900">Your observation workspace is ready to grow.</h2>
          <p className="mt-3 max-w-2xl leading-7 text-slate-600">
            Plant records, image uploads, and model analysis arrive in later phases. This dashboard intentionally contains no fabricated observations.
          </p>
        </section>
      </div>
    </main>
  );
}
