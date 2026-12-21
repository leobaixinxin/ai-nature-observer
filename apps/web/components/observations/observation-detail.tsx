"use client";

import Link from "next/link";
import { FormEvent, useRef, useState } from "react";

import { LogoutButton } from "../logout-button";
import {
  deleteMedia,
  mediaContentUrl,
  MediaAsset,
  Observation,
  Plant,
  uploadMedia,
} from "../../lib/api-client";

const maxImageBytes = 10 * 1024 * 1024;
const allowedTypes = new Set(["image/jpeg", "image/png", "image/webp"]);

type ObservationDetailProps = {
  observation: Observation;
  plant: Plant;
  initialMedia: MediaAsset[];
  username: string;
};

export function ObservationDetail({ observation, plant, initialMedia, username }: ObservationDetailProps) {
  const [media, setMedia] = useState(initialMedia);
  const [file, setFile] = useState<File | null>(null);
  const [busy, setBusy] = useState(false);
  const [error, setError] = useState<string | null>(null);
  const [previewErrors, setPreviewErrors] = useState<string[]>([]);
  const inputRef = useRef<HTMLInputElement>(null);

  async function submit(event: FormEvent<HTMLFormElement>) {
    event.preventDefault();
    if (!file) return;
    if (!allowedTypes.has(file.type)) {
      setError("Choose a JPEG, PNG, or WebP image.");
      return;
    }
    if (file.size > maxImageBytes) {
      setError("The image must be 10 MB or smaller.");
      return;
    }
    setBusy(true);
    setError(null);
    try {
      const uploaded = await uploadMedia(observation.id, file);
      setMedia((current) => [uploaded, ...current]);
      setFile(null);
      if (inputRef.current) inputRef.current.value = "";
    } catch (reason) {
      setError(reason instanceof Error ? reason.message : "Upload failed");
    } finally {
      setBusy(false);
    }
  }

  async function remove(mediaId: string) {
    setError(null);
    try {
      await deleteMedia(mediaId);
      setMedia((current) => current.filter((item) => item.id !== mediaId));
    } catch (reason) {
      setError(reason instanceof Error ? reason.message : "Delete failed");
    }
  }

  return (
    <main className="min-h-screen bg-gradient-to-br from-forest-50 via-white to-emerald-50 px-6 py-10 sm:px-10">
      <div className="mx-auto max-w-5xl">
        <nav className="mb-8 flex items-center justify-between text-sm">
          <Link className="font-semibold text-forest-700" href="/observations">Observations</Link>
          <LogoutButton username={username} />
        </nav>
        <header className="rounded-2xl border border-slate-200 bg-white p-6 shadow-sm sm:p-8">
          <p className="text-sm font-semibold uppercase tracking-[0.15em] text-forest-600">Observation</p>
          <h1 className="mt-2 text-3xl font-semibold text-forest-700">
            <Link className="hover:underline" href={`/plants/${plant.id}`}>{plant.name}</Link>
          </h1>
          <p className="mt-3 text-sm text-slate-500">
            <time dateTime={observation.observed_at}>{new Date(observation.observed_at).toLocaleString()}</time> · {observation.source}
          </p>
          <p className="mt-4 whitespace-pre-wrap text-slate-700">{observation.note || "No note added."}</p>
        </header>

        <section aria-labelledby="observation-images" className="mt-8">
          <h2 className="text-2xl font-semibold text-slate-900" id="observation-images">Images</h2>
          <p className="mt-2 text-sm text-slate-600">Upload JPEG, PNG, or WebP images up to 10 MB each.</p>
          <form className="mt-5 flex flex-wrap items-end gap-3 rounded-2xl border border-slate-200 bg-white p-5" onSubmit={submit}>
            <label className="grid gap-2 text-sm font-medium text-slate-700">
              Choose image
              <input ref={inputRef} accept="image/jpeg,image/png,image/webp" className="max-w-full text-sm" type="file" onChange={(event) => setFile(event.target.files?.[0] ?? null)} />
            </label>
            <button className="rounded-full bg-forest-600 px-5 py-2.5 text-sm font-semibold text-white disabled:opacity-50" disabled={!file || busy} type="submit">
              {busy ? "Uploading…" : "Upload image"}
            </button>
          </form>
          {error && <p className="mt-4 rounded-lg bg-red-50 p-3 text-sm text-red-700" role="alert">{error}</p>}
          {media.length === 0 ? (
            <p className="mt-5 rounded-2xl border border-dashed border-slate-300 p-8 text-center text-slate-500">No images uploaded yet.</p>
          ) : (
            <ul className="mt-5 grid gap-5 sm:grid-cols-2">
              {media.map((item, index) => (
                <li className="overflow-hidden rounded-2xl border border-slate-200 bg-white shadow-sm" key={item.id}>
                  {previewErrors.includes(item.id) ? (
                    <p className="flex h-56 items-center justify-center bg-slate-50 text-sm text-red-700" role="alert">Preview unavailable</p>
                  ) : (
                    // Private media is served through the authenticated API and is not processed by Next Image.
                    // eslint-disable-next-line @next/next/no-img-element
                    <img alt={`Observation image ${index + 1}`} className="h-56 w-full object-contain bg-slate-50" src={mediaContentUrl(item.id)} onError={() => setPreviewErrors((current) => [...current, item.id])} />
                  )}
                  <div className="flex items-center justify-between gap-3 p-4 text-sm">
                    <span className="text-slate-600">{item.width} × {item.height} · {Math.round(item.file_size / 1024)} KB</span>
                    <button className="font-medium text-red-700 underline" onClick={() => void remove(item.id)} type="button">Delete image</button>
                  </div>
                </li>
              ))}
            </ul>
          )}
        </section>
      </div>
    </main>
  );
}
