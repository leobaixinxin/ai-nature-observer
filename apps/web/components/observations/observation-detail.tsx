"use client";

import Link from "next/link";
import { ChangeEvent, useRef, useState } from "react";

import { LogoutButton } from "../logout-button";
import { ReviewPanel } from "./review-panel";
import {
  deleteMedia,
  analyzeObservation,
  AIAnalysis,
  getReviewStats,
  HumanReview,
  mediaContentUrl,
  MediaAsset,
  Observation,
  Plant,
  ReviewStats,
  uploadMedia,
} from "../../lib/api-client";

const maxImageBytes = 10 * 1024 * 1024;
const allowedTypes = new Set(["image/jpeg", "image/png", "image/webp"]);

type ObservationDetailProps = {
  observation: Observation;
  plant: Plant;
  initialMedia: MediaAsset[];
  initialAnalyses?: AIAnalysis[];
  initialReviews?: Record<string, HumanReview[]>;
  initialReviewStats?: ReviewStats;
  username: string;
};

export function ObservationDetail({ observation, plant, initialMedia, initialAnalyses = [], initialReviews = {}, initialReviewStats, username }: ObservationDetailProps) {
  const [media, setMedia] = useState(initialMedia);
  const [busy, setBusy] = useState(false);
  const [error, setError] = useState<string | null>(null);
  const [previewErrors, setPreviewErrors] = useState<string[]>([]);
  const [analyses, setAnalyses] = useState(initialAnalyses);
  const [analysisBusy, setAnalysisBusy] = useState(false);
  const [reviewStats, setReviewStats] = useState(initialReviewStats);

  function refreshStats() {
    void getReviewStats().then(setReviewStats).catch((cause: unknown) => {
      setError(cause instanceof Error ? cause.message : "Review statistics unavailable");
    });
  }
  const inputRef = useRef<HTMLInputElement>(null);

  async function uploadSelectedImage(event: ChangeEvent<HTMLInputElement>) {
    const file = event.currentTarget.files?.[0];
    // Reset immediately so selecting the same file again works after a failed upload.
    event.currentTarget.value = "";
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

  async function runAnalysis() {
    setAnalysisBusy(true);
    setError(null);
    try {
      const analysis = await analyzeObservation(observation.id);
      setAnalyses((current) => [analysis, ...current]);
    } catch (reason) {
      setError(reason instanceof Error ? reason.message : "Analysis failed");
    } finally {
      setAnalysisBusy(false);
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
          <div className="mt-5 rounded-2xl border border-slate-200 bg-white p-5">
            <input ref={inputRef} accept="image/jpeg,image/png,image/webp" aria-label="Select image to upload" className="hidden" type="file" onChange={(event) => void uploadSelectedImage(event)} />
            <button className="rounded-full bg-forest-600 px-5 py-2.5 text-sm font-semibold text-white disabled:opacity-50" disabled={busy} onClick={() => inputRef.current?.click()} type="button">
              {busy ? "Uploading…" : "Upload image"}
            </button>
          </div>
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

        <section aria-labelledby="observation-analysis" className="mt-8">
          <div className="flex flex-wrap items-center justify-between gap-3">
            <div>
              <h2 className="text-2xl font-semibold text-slate-900" id="observation-analysis">AI analysis</h2>
              <p className="mt-2 text-sm text-slate-600">The model output is a hypothesis and needs human review.</p>
            </div>
            <button className="rounded-full bg-forest-600 px-5 py-2.5 text-sm font-semibold text-white disabled:opacity-50" disabled={media.length === 0 || analysisBusy} onClick={() => void runAnalysis()} type="button">
              {analysisBusy ? "Analyzing..." : "Analyze images"}
            </button>
          </div>
          {reviewStats && <p className="mt-4 rounded-lg bg-white p-3 text-sm text-slate-700">Your reviews: {reviewStats.reviewed_analyses} analyses · {reviewStats.confirmed} confirmed · {reviewStats.corrected} corrected · {reviewStats.rejected} rejected · {reviewStats.unable_to_determine} undecided · {reviewStats.correction_events} correction events</p>}
          {analyses.length === 0 ? (
            <p className="mt-5 rounded-2xl border border-dashed border-slate-300 p-8 text-center text-slate-500">No analysis yet. Upload an image and run an analysis.</p>
          ) : (
            <div className="mt-5 grid gap-4">
              {analyses.map((analysis) => (
                <article className="rounded-2xl border border-slate-200 bg-white p-5 shadow-sm" key={analysis.id}>
                  <div className="flex flex-wrap items-center justify-between gap-3">
                    <p className="font-semibold text-slate-900">{analysis.status === "succeeded" ? "Analysis result" : `Analysis ${analysis.status}`}</p>
                    <span className="text-xs text-slate-500">{analysis.provider} / {analysis.model_name} · {analysis.latency_ms ?? "—"} ms</span>
                  </div>
                  {analysis.status === "failed" ? (
                    <p className="mt-3 rounded-lg bg-red-50 p-3 text-sm text-red-700">Unable to analyze this image ({analysis.error_code ?? "unknown_error"}).</p>
                  ) : analysis.result && (
                    <div className="mt-3 grid gap-3 text-sm text-slate-700">
                      <p>{analysis.result.summary}</p>
                      {analysis.result.observed_features.length > 0 && <div><p className="font-semibold">Model-described visible features</p><ul className="mt-1 list-disc pl-5">{analysis.result.observed_features.map((feature) => <li key={`${feature.feature}-${feature.value}`}>{feature.feature}: {feature.value} ({feature.evidence})</li>)}</ul></div>}
                      {analysis.result.hypotheses.length > 0 && <div><p className="font-semibold">Hypotheses</p><ul className="mt-1 list-disc pl-5">{analysis.result.hypotheses.map((hypothesis) => <li key={hypothesis.label}>{hypothesis.label}: {hypothesis.reason} (model score {hypothesis.confidence_score})</li>)}</ul></div>}
                      {analysis.result.uncertainties.length > 0 && <div><p className="font-semibold">Uncertainties</p><ul className="mt-1 list-disc pl-5">{analysis.result.uncertainties.map((item) => <li key={item}>{item}</li>)}</ul></div>}
                      {analysis.result.suggested_actions.length > 0 && <div><p className="font-semibold">Suggested actions</p><ul className="mt-1 list-disc pl-5">{analysis.result.suggested_actions.map((item) => <li key={item}>{item}</li>)}</ul></div>}
                      {analysis.result.needs_human_review && <p className="rounded-lg bg-amber-50 p-3 text-amber-800">The model requested human review for this analysis.</p>}
                      <p className="text-xs text-slate-500">Model scores are uncalibrated. Visible features are model descriptions of the image; verify them against the original image.</p>
                    </div>
                  )}
                  <ReviewPanel analysis={analysis} initialReviews={initialReviews[analysis.id] ?? []} onSaved={refreshStats} />
                </article>
              ))}
            </div>
          )}
        </section>
      </div>
    </main>
  );
}
