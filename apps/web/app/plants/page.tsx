"use client";

import Link from "next/link";
import { useRouter } from "next/navigation";
import { FormEvent, useCallback, useEffect, useState } from "react";

import { LogoutButton } from "../../components/logout-button";
import { archivePlant, createPlant, getCurrentUser, getPlants, Plant } from "../../lib/api-client";

export default function PlantsPage() {
  const router = useRouter();
  const [plants, setPlants] = useState<Plant[]>([]);
  const [name, setName] = useState("");
  const [species, setSpecies] = useState("");
  const [description, setDescription] = useState("");
  const [username, setUsername] = useState<string | null>(null);
  const [error, setError] = useState<string | null>(null);
  const [saving, setSaving] = useState(false);

  const loadPlants = useCallback(async () => {
    try {
      const user = await getCurrentUser();
      if (user === null) {
        router.replace("/login");
        return;
      }
      setUsername(user.username);
      setPlants(await getPlants());
      setError(null);
    } catch (reason) {
      setError(reason instanceof Error ? reason.message : "Unable to load plants");
    }
  }, [router]);

  useEffect(() => {
    void loadPlants();
  }, [loadPlants]);

  async function handleSubmit(event: FormEvent<HTMLFormElement>) {
    event.preventDefault();
    if (!name.trim()) return;
    setSaving(true);
    try {
      await createPlant({
        name: name.trim(),
        species: species.trim() || undefined,
        description: description.trim() || undefined,
      });
      setName("");
      setSpecies("");
      setDescription("");
      await loadPlants();
    } catch (reason) {
      setError(reason instanceof Error ? reason.message : "Unable to create plant");
    } finally {
      setSaving(false);
    }
  }

  async function handleArchive(id: string) {
    try {
      await archivePlant(id);
      await loadPlants();
    } catch (reason) {
      setError(reason instanceof Error ? reason.message : "Unable to archive plant");
    }
  }

  return (
    <main className="min-h-screen bg-gradient-to-br from-forest-50 via-white to-emerald-50 px-6 py-10 sm:px-10">
      <div className="mx-auto max-w-5xl">
        <nav className="mb-8 flex items-center justify-between text-sm">
          <Link className="font-semibold text-forest-700" href="/">AI Nature Observer</Link>
          <div className="flex items-center gap-5">
            <Link className="text-forest-600 underline" href="/observations">Observations</Link>
            <LogoutButton username={username} />
          </div>
        </nav>
        <h1 className="text-4xl font-semibold tracking-tight text-forest-700">Plants</h1>
        <p className="mt-2 text-slate-600">Create and archive the plants you are observing.</p>

        <form className="mt-8 grid gap-4 rounded-2xl border border-slate-200 bg-white p-6 shadow-sm" onSubmit={handleSubmit}>
          <h2 className="text-xl font-semibold text-slate-900">New plant</h2>
          <div className="grid gap-4 sm:grid-cols-2">
            <label className="grid gap-2 text-sm font-medium text-slate-700">
              Name
              <input className="rounded-lg border border-slate-300 px-3 py-2" value={name} onChange={(event) => setName(event.target.value)} required />
            </label>
            <label className="grid gap-2 text-sm font-medium text-slate-700">
              Species (optional)
              <input className="rounded-lg border border-slate-300 px-3 py-2" value={species} onChange={(event) => setSpecies(event.target.value)} />
            </label>
          </div>
          <label className="grid gap-2 text-sm font-medium text-slate-700">
            Description (optional)
            <textarea className="rounded-lg border border-slate-300 px-3 py-2" rows={3} value={description} onChange={(event) => setDescription(event.target.value)} />
          </label>
          <button className="w-fit rounded-full bg-forest-600 px-5 py-2.5 text-sm font-semibold text-white disabled:opacity-50" disabled={saving} type="submit">
            {saving ? "Saving…" : "Create plant"}
          </button>
        </form>

        {error && <p className="mt-4 rounded-lg bg-red-50 p-3 text-sm text-red-700">{error}</p>}
        <section className="mt-8 grid gap-4">
          {plants.length === 0 && <p className="rounded-2xl border border-dashed border-slate-300 p-8 text-center text-slate-500">No plants yet.</p>}
          {plants.map((plant) => (
            <article className="flex items-start justify-between rounded-2xl border border-slate-200 bg-white p-5 shadow-sm" key={plant.id}>
              <div>
                <h2 className="text-lg font-semibold text-slate-900">
                  <Link className="hover:text-forest-700 hover:underline" href={`/plants/${plant.id}`}>
                    {plant.name}
                  </Link>
                </h2>
                {plant.species && <p className="mt-1 text-sm italic text-slate-500">{plant.species}</p>}
                {plant.description && <p className="mt-2 text-sm text-slate-600">{plant.description}</p>}
              </div>
              <button className="text-sm font-medium text-slate-500 underline" type="button" onClick={() => void handleArchive(plant.id)}>
                Archive
              </button>
            </article>
          ))}
        </section>
      </div>
    </main>
  );
}
