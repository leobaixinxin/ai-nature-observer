"use client";

import Link from "next/link";
import { useRouter } from "next/navigation";
import { FormEvent, useCallback, useEffect, useMemo, useRef, useState } from "react";

import {
  createObservation,
  getCurrentUser,
  getObservations,
  getPlants,
  Observation,
  Plant,
  uploadMedia,
  updateObservation,
} from "../../lib/api-client";
import { LogoutButton } from "../../components/logout-button";

export default function ObservationsPage() {
  const router = useRouter();
  const [plants, setPlants] = useState<Plant[]>([]);
  const [observations, setObservations] = useState<Observation[]>([]);
  const [plantId, setPlantId] = useState("");
  const [observedAt, setObservedAt] = useState("");
  const [source, setSource] = useState<"manual" | "camera" | "import">("manual");
  const [note, setNote] = useState("");
  const [image, setImage] = useState<File | null>(null);
  const [username, setUsername] = useState<string | null>(null);
  const [saving, setSaving] = useState(false);
  const [editing, setEditing] = useState<string | null>(null);
  const [draftNote, setDraftNote] = useState("");
  const [error, setError] = useState<string | null>(null);
  const [retryObservationId, setRetryObservationId] = useState<string | null>(null);
  const imageInputRef = useRef<HTMLInputElement>(null);
  const plantsById = useMemo(() => new Map(plants.map((plant) => [plant.id, plant])), [plants]);
  const activePlants = useMemo(() => plants.filter((plant) => !plant.archived_at), [plants]);

  const loadData = useCallback(async () => {
    try {
      const user = await getCurrentUser();
      if (user === null) {
        router.replace("/login");
        return;
      }
      setUsername(user.username);
      const [loadedPlants, loadedObservations] = await Promise.all([getPlants(true), getObservations()]);
      setPlants(loadedPlants);
      setObservations(loadedObservations);
      const active = loadedPlants.filter((plant) => !plant.archived_at);
      setPlantId((current) => {
        if (active.some((plant) => plant.id === current)) return current;
        const requested = new URLSearchParams(window.location.search).get("plant_id");
        return active.find((plant) => plant.id === requested)?.id ?? active[0]?.id ?? "";
      });
      setError(null);
    } catch (reason) {
      setError(reason instanceof Error ? reason.message : "Unable to load observations");
    }
  }, [router]);

  useEffect(() => {
    void loadData();
  }, [loadData]);

  async function handleSubmit(event: FormEvent<HTMLFormElement>) {
    event.preventDefault();
    if (!plantId || !observedAt) return;
    if (image && !["image/jpeg", "image/png", "image/webp"].includes(image.type)) {
      setError("Choose a JPEG, PNG, or WebP image.");
      return;
    }
    if (image && image.size > 10 * 1024 * 1024) {
      setError("The image must be 10 MB or smaller.");
      return;
    }
    setSaving(true);
    setError(null);
    setRetryObservationId(null);
    try {
      const created = await createObservation({ plant_id: plantId, observed_at: new Date(observedAt).toISOString(), source, note: note.trim() || undefined });
      if (image) {
        try {
          await uploadMedia(created.id, image);
        } catch (reason) {
          setObservations((current) => [created, ...current]);
          setRetryObservationId(created.id);
          setError(`Observation saved, but the image upload failed: ${reason instanceof Error ? reason.message : "Unknown error"}`);
          setObservedAt("");
          setNote("");
          setImage(null);
          if (imageInputRef.current) imageInputRef.current.value = "";
          return;
        }
      }
      setObservedAt("");
      setNote("");
      setImage(null);
      if (imageInputRef.current) imageInputRef.current.value = "";
      router.push(`/observations/${created.id}`);
    } catch (reason) {
      setError(reason instanceof Error ? reason.message : "Unable to create observation");
    } finally {
      setSaving(false);
    }
  }

  async function saveNote(observation: Observation) {
    try {
      const updated = await updateObservation(observation.id, draftNote);
      setObservations((current) => current.map((item) => (item.id === updated.id ? updated : item)));
      setEditing(null);
    } catch (reason) {
      setError(reason instanceof Error ? reason.message : "Unable to update observation");
    }
  }

  return (
    <main className="min-h-screen bg-gradient-to-br from-forest-50 via-white to-emerald-50 px-6 py-10 sm:px-10">
      <div className="mx-auto max-w-5xl">
        <nav className="mb-8 flex items-center justify-between text-sm">
          <Link className="font-semibold text-forest-700" href="/">AI Nature Observer</Link>
          <div className="flex items-center gap-5">
            <Link className="text-forest-600 underline" href="/plants">Plants</Link>
            <LogoutButton username={username} />
          </div>
        </nav>
        <h1 className="text-4xl font-semibold tracking-tight text-forest-700">Observations</h1>
        <p className="mt-2 text-slate-600">Create an observation and add a plant image here. You can also add images to existing observations.</p>

        <form className="mt-8 grid gap-4 rounded-2xl border border-slate-200 bg-white p-6 shadow-sm" onSubmit={handleSubmit}>
          <h2 className="text-xl font-semibold text-slate-900">New observation</h2>
          <div className="grid gap-4 sm:grid-cols-3">
            <label className="grid gap-2 text-sm font-medium text-slate-700">
              Plant
              <select className="rounded-lg border border-slate-300 px-3 py-2" value={plantId} onChange={(event) => setPlantId(event.target.value)} required>
                <option value="">Select a plant</option>
                {activePlants.map((plant) => <option key={plant.id} value={plant.id}>{plant.name}</option>)}
              </select>
            </label>
            <label className="grid gap-2 text-sm font-medium text-slate-700">
              Observed at
              <input className="rounded-lg border border-slate-300 px-3 py-2" type="datetime-local" value={observedAt} onChange={(event) => setObservedAt(event.target.value)} required />
            </label>
            <label className="grid gap-2 text-sm font-medium text-slate-700">
              Source
              <select className="rounded-lg border border-slate-300 px-3 py-2" value={source} onChange={(event) => setSource(event.target.value as typeof source)}>
                <option value="manual">Manual</option>
                <option value="camera">Camera</option>
                <option value="import">Import</option>
              </select>
            </label>
          </div>
          <label className="grid gap-2 text-sm font-medium text-slate-700">
            Note
            <textarea className="rounded-lg border border-slate-300 px-3 py-2" rows={3} value={note} onChange={(event) => setNote(event.target.value)} />
          </label>
          <label className="grid gap-2 text-sm font-medium text-slate-700">
            Plant image (optional)
            <input ref={imageInputRef} accept="image/jpeg,image/png,image/webp" className="max-w-full text-sm" type="file" onChange={(event) => setImage(event.target.files?.[0] ?? null)} />
            <span className="font-normal text-slate-500">JPEG, PNG, or WebP, up to 10 MB.</span>
          </label>
          <button className="w-fit rounded-full bg-forest-600 px-5 py-2.5 text-sm font-semibold text-white disabled:opacity-50" disabled={saving} type="submit">{saving ? "Saving..." : image ? "Save observation and upload image" : "Save observation"}</button>
        </form>

        {error && <p className="mt-4 rounded-lg bg-red-50 p-3 text-sm text-red-700" role="alert">{error}{retryObservationId && <> <Link className="font-semibold underline" href={`/observations/${retryObservationId}`}>Open observation to retry upload</Link></>}</p>}
        <section className="mt-8 grid gap-4">
          {observations.length === 0 && <p className="rounded-2xl border border-dashed border-slate-300 p-8 text-center text-slate-500">No observations yet.</p>}
          {observations.map((observation) => (
            <article className="rounded-2xl border border-slate-200 bg-white p-5 shadow-sm" key={observation.id}>
              <div className="flex items-start justify-between gap-4">
                <div>
                  <h2 className="text-lg font-semibold text-slate-900">
                    <Link className="hover:text-forest-700 hover:underline" href={`/plants/${observation.plant_id}`}>
                      {plantsById.get(observation.plant_id)?.name ?? "Unknown plant"}
                    </Link>
                    {plantsById.get(observation.plant_id)?.archived_at && (
                      <span className="ml-2 text-xs font-normal text-slate-500">Archived</span>
                    )}
                  </h2>
                  <p className="mt-1 text-sm text-slate-500">{new Date(observation.observed_at).toLocaleString()} · {observation.source}</p>
                  <Link className="mt-2 inline-block text-sm font-medium text-forest-700 underline" href={`/observations/${observation.id}`}>Upload image / View observation</Link>
                </div>
                {editing !== observation.id && <button className="text-sm font-medium text-forest-600 underline" type="button" onClick={() => { setEditing(observation.id); setDraftNote(observation.note ?? ""); }}>Edit note</button>}
              </div>
              {editing === observation.id ? (
                <div className="mt-4 flex gap-3">
                  <textarea className="min-w-0 flex-1 rounded-lg border border-slate-300 px-3 py-2 text-sm" rows={2} value={draftNote} onChange={(event) => setDraftNote(event.target.value)} />
                  <button className="self-start rounded-full bg-forest-600 px-4 py-2 text-sm font-semibold text-white" type="button" onClick={() => void saveNote(observation)}>Save</button>
                </div>
              ) : (
                <p className="mt-3 text-sm text-slate-600">{observation.note || "No note added."}</p>
              )}
            </article>
          ))}
        </section>
      </div>
    </main>
  );
}
