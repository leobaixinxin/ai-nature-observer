import { renderToStaticMarkup } from "react-dom/server";
import { describe, expect, it } from "vitest";

import type { AIAnalysis, HumanReview } from "../../lib/api-client";
import { ReviewPanel } from "./review-panel";

const analysis: AIAnalysis = {
  id: "00000000-0000-0000-0000-000000000001",
  observation_id: "00000000-0000-0000-0000-000000000002",
  provider: "mock",
  model_name: "mock",
  prompt_version: "v1",
  status: "succeeded",
  result: {
    summary: "Leaf shape visible",
    observed_features: [],
    hypotheses: [{ label: "Fern", reason: "Leaf shape", confidence_score: 0.6 }],
    uncertainties: ["Blurred image"],
    suggested_actions: [],
    needs_human_review: true,
  },
  raw_response: null,
  latency_ms: 5,
  input_tokens: null,
  output_tokens: null,
  error_code: null,
  created_at: "2026-12-21T08:30:00Z",
};

const review: HumanReview = {
  id: "00000000-0000-0000-0000-000000000003",
  analysis_id: analysis.id,
  reviewer_id: "00000000-0000-0000-0000-000000000004",
  status: "corrected",
  corrected_result: { label: "Oak" },
  reason: "Leaf margins differ",
  created_at: "2026-12-22T08:30:00Z",
};

describe("human review", () => {
  it("shows the original candidate beside the saved human correction and reason", () => {
    const html = renderToStaticMarkup(
      <ReviewPanel analysis={analysis} initialReviews={[review]} onSaved={() => undefined} />,
    );
    expect(html).toContain("Model candidates: Fern");
    expect(html).toContain("Human conclusion: Oak");
    expect(html).toContain("Reason: Leaf margins differ");
    expect(html).toContain("Unable to determine");
  });

  it("does not offer review controls for failed analyses", () => {
    const html = renderToStaticMarkup(
      <ReviewPanel analysis={{ ...analysis, status: "failed", result: null }} initialReviews={[]} onSaved={() => undefined} />,
    );
    expect(html).toBe("");
  });
});
