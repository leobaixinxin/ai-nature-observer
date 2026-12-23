"use client";

import { FormEvent, useState } from "react";

import { AIAnalysis, createReview, HumanReview, ReviewStatus } from "../../lib/api-client";

const statusLabel: Record<ReviewStatus, string> = {
  confirmed: "Confirmed",
  corrected: "Corrected",
  rejected: "Rejected",
  unable_to_determine: "Unable to determine",
};

type Props = {
  analysis: AIAnalysis;
  initialReviews: HumanReview[];
  onSaved: () => void;
};

export function ReviewPanel({ analysis, initialReviews, onSaved }: Props) {
  const [reviews, setReviews] = useState(initialReviews);
  const [status, setStatus] = useState<ReviewStatus>("confirmed");
  const [label, setLabel] = useState(analysis.result?.hypotheses[0]?.label ?? "");
  const [reason, setReason] = useState("");
  const [busy, setBusy] = useState(false);
  const [error, setError] = useState<string | null>(null);
  if (analysis.status !== "succeeded" || !analysis.result) return null;

  const latest = reviews.at(-1);

  async function submit(event: FormEvent<HTMLFormElement>) {
    event.preventDefault();
    setBusy(true);
    setError(null);
    try {
      const saved = await createReview(analysis.id, {
        status,
        ...((status === "confirmed" || status === "corrected") ? { label: label.trim() } : {}),
        ...(reason.trim() ? { reason: reason.trim() } : {}),
      });
      setReviews((current) => [...current, saved]);
      setReason("");
      onSaved();
    } catch (cause) {
      setError(cause instanceof Error ? cause.message : "Review could not be saved");
    } finally {
      setBusy(false);
    }
  }

  return (
    <section aria-label="Human review" className="mt-5 border-t border-slate-200 pt-5 text-sm">
      <h3 className="font-semibold text-slate-900">Human review</h3>
      <p className="mt-1 text-slate-600">The model output stays unchanged. Each review adds a dated record.</p>
      {latest && <p className="mt-3 rounded-lg bg-emerald-50 p-3 text-emerald-900">Latest review: {statusLabel[latest.status]}{latest.corrected_result?.label ? ` · ${latest.corrected_result.label}` : ""}</p>}
      <form className="mt-4 grid gap-3" onSubmit={(event) => void submit(event)}>
        <label className="grid gap-1 font-medium">Decision
          <select className="rounded-lg border border-slate-300 p-2" value={status} onChange={(event) => {
            const next = event.target.value as ReviewStatus;
            setStatus(next);
            setLabel(next === "confirmed" ? (analysis.result?.hypotheses[0]?.label ?? "") : "");
          }}>
            {Object.entries(statusLabel).map(([value, name]) => <option key={value} value={value}>{name}</option>)}
          </select>
        </label>
        {status === "confirmed" && <label className="grid gap-1 font-medium">Model candidate
          <select className="rounded-lg border border-slate-300 p-2" required value={label} onChange={(event) => setLabel(event.target.value)}>
            {analysis.result.hypotheses.length === 0 && <option value="">No candidates available</option>}
            {analysis.result.hypotheses.map((item) => <option key={item.label} value={item.label}>{item.label}</option>)}
          </select>
        </label>}
        {status === "corrected" && <label className="grid gap-1 font-medium">Your identification
          <input className="rounded-lg border border-slate-300 p-2" maxLength={255} required value={label} onChange={(event) => setLabel(event.target.value)} />
        </label>}
        <label className="grid gap-1 font-medium">Reason{status === "corrected" || status === "rejected" ? " (required)" : " (optional)"}
          <textarea className="rounded-lg border border-slate-300 p-2" maxLength={2000} required={status === "corrected" || status === "rejected"} rows={2} value={reason} onChange={(event) => setReason(event.target.value)} />
        </label>
        <button className="w-fit rounded-full bg-forest-600 px-5 py-2 font-semibold text-white disabled:opacity-50" disabled={busy || (status === "confirmed" && analysis.result.hypotheses.length === 0)} type="submit">{busy ? "Saving..." : "Save review"}</button>
        {error && <p className="text-red-700" role="alert">{error}</p>}
      </form>
      {reviews.length > 0 && <div className="mt-6">
        <h4 className="font-semibold">Review history and comparison</h4>
        <ol className="mt-2 grid gap-3">
          {[...reviews].reverse().map((review) => <li className="rounded-lg border border-slate-200 p-3" key={review.id}>
            <p className="font-semibold">{statusLabel[review.status]} <time className="font-normal text-slate-500" dateTime={review.created_at}>{new Date(review.created_at).toLocaleString()}</time></p>
            <div className="mt-2 grid gap-2 sm:grid-cols-2">
              <p>Model candidates: {analysis.result?.hypotheses.map((item) => item.label).join(", ") || "None"}</p>
              <p>Human conclusion: {review.corrected_result?.label ?? statusLabel[review.status]}</p>
            </div>
            {review.reason && <p className="mt-2 text-slate-600">Reason: {review.reason}</p>}
          </li>)}
        </ol>
      </div>}
    </section>
  );
}
