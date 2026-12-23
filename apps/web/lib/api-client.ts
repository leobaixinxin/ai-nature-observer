import { z } from "zod";

const healthResponseSchema = z.object({
  status: z.literal("ok"),
  service: z.string(),
  database: z.enum(["connected", "not_configured", "unavailable"]),
});

const apiBaseUrl =
  typeof window === "undefined"
    ? (process.env.API_INTERNAL_BASE_URL ?? "http://127.0.0.1:8000")
    : (process.env.NEXT_PUBLIC_API_BASE_URL ?? "http://localhost:8000");

const plantSchema = z.object({
  id: z.string().uuid(),
  name: z.string(),
  species: z.string().nullable(),
  description: z.string().nullable(),
  created_at: z.string(),
  updated_at: z.string(),
  archived_at: z.string().nullable(),
});

const observationSchema = z.object({
  id: z.string().uuid(),
  plant_id: z.string().uuid(),
  observed_at: z.string(),
  source: z.string(),
  note: z.string().nullable(),
  created_at: z.string(),
});

const userSchema = z.object({
  id: z.string().uuid(),
  username: z.string(),
  created_at: z.string(),
});

const mediaSchema = z.object({
  id: z.string().uuid(),
  observation_id: z.string().uuid(),
  mime_type: z.enum(["image/jpeg", "image/png", "image/webp"]),
  file_size: z.number().int().nonnegative(),
  width: z.number().int().positive().nullable(),
  height: z.number().int().positive().nullable(),
  checksum: z.string(),
  created_at: z.string(),
});

const observedFeatureSchema = z.object({
  feature: z.string(),
  value: z.string(),
  evidence: z.string(),
});

const hypothesisSchema = z.object({
  label: z.string(),
  reason: z.string(),
  confidence_score: z.number(),
});

const observationAnalysisSchema = z.object({
  summary: z.string(),
  observed_features: z.array(observedFeatureSchema),
  hypotheses: z.array(hypothesisSchema),
  uncertainties: z.array(z.string()),
  suggested_actions: z.array(z.string()),
  needs_human_review: z.boolean(),
});

const aiAnalysisSchema = z.object({
  id: z.string().uuid(),
  observation_id: z.string().uuid(),
  provider: z.string(),
  model_name: z.string(),
  prompt_version: z.string(),
  status: z.enum(["processing", "succeeded", "failed"]),
  result: observationAnalysisSchema.nullable(),
  raw_response: z.record(z.unknown()).nullable(),
  latency_ms: z.number().int().nonnegative().nullable(),
  input_tokens: z.number().int().nonnegative().nullable(),
  output_tokens: z.number().int().nonnegative().nullable(),
  error_code: z.string().nullable(),
  created_at: z.string(),
});

const reviewStatusSchema = z.enum(["confirmed", "corrected", "rejected", "unable_to_determine"]);
const reviewSchema = z.object({
  id: z.string().uuid(),
  analysis_id: z.string().uuid(),
  reviewer_id: z.string().uuid().nullable(),
  status: reviewStatusSchema,
  corrected_result: z.object({ label: z.string() }).nullable(),
  reason: z.string().nullable(),
  created_at: z.string(),
});
const reviewStatsSchema = z.object({
  reviewed_analyses: z.number().int().nonnegative(),
  confirmed: z.number().int().nonnegative(),
  corrected: z.number().int().nonnegative(),
  rejected: z.number().int().nonnegative(),
  unable_to_determine: z.number().int().nonnegative(),
  correction_events: z.number().int().nonnegative(),
});

export type HealthResponse = z.infer<typeof healthResponseSchema>;
export type Plant = z.infer<typeof plantSchema>;
export type Observation = z.infer<typeof observationSchema>;
export type User = z.infer<typeof userSchema>;
export type MediaAsset = z.infer<typeof mediaSchema>;
export type AIAnalysis = z.infer<typeof aiAnalysisSchema>;
export type HumanReview = z.infer<typeof reviewSchema>;
export type ReviewStats = z.infer<typeof reviewStatsSchema>;
export type ReviewStatus = z.infer<typeof reviewStatusSchema>;

async function request<T>(path: string, schema: z.ZodType<T>, init?: RequestInit): Promise<T> {
  const response = await fetch(`${apiBaseUrl}${path}`, {
    credentials: "include",
    headers: { "Content-Type": "application/json", ...init?.headers },
    ...init,
  });

  if (!response.ok) {
    const detail = await response.text();
    throw new Error(detail || `API request failed with status ${response.status}`);
  }

  return schema.parse(await response.json());
}

export async function getCurrentUser(cookieHeader?: string): Promise<User | null> {
  const response = await fetch(`${apiBaseUrl}/api/v1/auth/me`, {
    credentials: "include",
    cache: "no-store",
    headers: cookieHeader ? { Cookie: cookieHeader } : undefined,
  });
  if (response.status === 401) return null;
  if (!response.ok) throw new Error(`Authentication request failed with status ${response.status}`);
  return userSchema.parse(await response.json());
}

export function registerUser(username: string, password: string): Promise<User> {
  return request("/api/v1/auth/register", userSchema, {
    method: "POST",
    body: JSON.stringify({ username, password }),
  });
}

export function loginUser(username: string, password: string): Promise<User> {
  return request("/api/v1/auth/login", userSchema, {
    method: "POST",
    body: JSON.stringify({ username, password }),
  });
}

export async function logoutUser(): Promise<void> {
  const response = await fetch(`${apiBaseUrl}/api/v1/auth/logout`, {
    method: "POST",
    credentials: "include",
  });
  if (!response.ok) throw new Error(`Logout failed with status ${response.status}`);
}

export async function getPlant(
  plantId: string,
  signal?: AbortSignal,
  cookieHeader?: string,
): Promise<Plant | null> {
  const response = await fetch(`${apiBaseUrl}/api/v1/plants/${encodeURIComponent(plantId)}`, {
    signal,
    cache: "no-store",
    credentials: "include",
    headers: cookieHeader ? { Cookie: cookieHeader } : undefined,
  });

  if (response.status === 404) return null;
  if (!response.ok) {
    const detail = await response.text();
    throw new Error(detail || `API request failed with status ${response.status}`);
  }

  return plantSchema.parse(await response.json());
}

export async function getHealth(signal?: AbortSignal): Promise<HealthResponse> {
  const response = await fetch(`${apiBaseUrl}/api/v1/health`, { signal });

  if (!response.ok) {
    throw new Error(`Health request failed with status ${response.status}`);
  }

  return healthResponseSchema.parse(await response.json());
}

export function getPlants(includeArchived = false, signal?: AbortSignal): Promise<Plant[]> {
  const query = includeArchived ? "?include_archived=true" : "";
  return request(`/api/v1/plants${query}`, z.array(plantSchema), { signal });
}

export function createPlant(
  payload: { name: string; species?: string; description?: string },
): Promise<Plant> {
  return request("/api/v1/plants", plantSchema, {
    method: "POST",
    body: JSON.stringify(payload),
  });
}

export function archivePlant(plantId: string): Promise<Plant> {
  return request(`/api/v1/plants/${plantId}/archive`, plantSchema, { method: "POST" });
}

export function getObservations(
  plantId?: string,
  signal?: AbortSignal,
  cookieHeader?: string,
): Promise<Observation[]> {
  const query = plantId ? `?plant_id=${encodeURIComponent(plantId)}` : "";
  return request(`/api/v1/observations${query}`, z.array(observationSchema), {
    signal,
    cache: "no-store",
    headers: cookieHeader ? { Cookie: cookieHeader } : undefined,
  });
}

export function getRecentObservations(
  plantId: string,
  limit = 5,
  cookieHeader?: string,
): Promise<Observation[]> {
  const query = new URLSearchParams({ plant_id: plantId, limit: String(limit) });
  return request(`/api/v1/observations?${query}`, z.array(observationSchema), {
    cache: "no-store",
    headers: cookieHeader ? { Cookie: cookieHeader } : undefined,
  });
}

export async function getObservation(
  observationId: string,
  cookieHeader?: string,
): Promise<Observation | null> {
  const response = await fetch(`${apiBaseUrl}/api/v1/observations/${encodeURIComponent(observationId)}`, {
    cache: "no-store",
    credentials: "include",
    headers: cookieHeader ? { Cookie: cookieHeader } : undefined,
  });
  if (response.status === 404) return null;
  if (!response.ok) throw new Error(`Observation request failed with status ${response.status}`);
  return observationSchema.parse(await response.json());
}

export function getMedia(observationId: string, cookieHeader?: string): Promise<MediaAsset[]> {
  return request(
    `/api/v1/observations/${encodeURIComponent(observationId)}/media`,
    z.array(mediaSchema),
    {
      cache: "no-store",
      headers: cookieHeader ? { Cookie: cookieHeader } : undefined,
    },
  );
}

export function getAnalyses(observationId: string, cookieHeader?: string): Promise<AIAnalysis[]> {
  return request(
    `/api/v1/observations/${encodeURIComponent(observationId)}/analyses`,
    z.array(aiAnalysisSchema),
    {
      cache: "no-store",
      headers: cookieHeader ? { Cookie: cookieHeader } : undefined,
    },
  );
}

export function analyzeObservation(observationId: string): Promise<AIAnalysis> {
  return request(`/api/v1/observations/${encodeURIComponent(observationId)}/analyze`, aiAnalysisSchema, {
    method: "POST",
  });
}

export function getReviews(analysisId: string, cookieHeader?: string): Promise<HumanReview[]> {
  return request(`/api/v1/analyses/${encodeURIComponent(analysisId)}/reviews`, z.array(reviewSchema), {
    cache: "no-store",
    headers: cookieHeader ? { Cookie: cookieHeader } : undefined,
  });
}

export function createReview(
  analysisId: string,
  payload: { status: ReviewStatus; label?: string; reason?: string },
): Promise<HumanReview> {
  return request(`/api/v1/analyses/${encodeURIComponent(analysisId)}/reviews`, reviewSchema, {
    method: "POST",
    body: JSON.stringify(payload),
  });
}

export function getReviewStats(cookieHeader?: string): Promise<ReviewStats> {
  return request("/api/v1/reviews/stats", reviewStatsSchema, {
    cache: "no-store",
    headers: cookieHeader ? { Cookie: cookieHeader } : undefined,
  });
}

export function mediaContentUrl(mediaId: string): string {
  const publicApiBaseUrl = process.env.NEXT_PUBLIC_API_BASE_URL ?? "http://localhost:8000";
  return `${publicApiBaseUrl}/api/v1/media/${encodeURIComponent(mediaId)}/content`;
}

export async function uploadMedia(observationId: string, file: File): Promise<MediaAsset> {
  const body = new FormData();
  body.append("file", file);
  const response = await fetch(`${apiBaseUrl}/api/v1/observations/${encodeURIComponent(observationId)}/media`, {
    method: "POST",
    credentials: "include",
    body,
  });
  if (!response.ok) {
    const detail = await response.text();
    throw new Error(detail || `Upload failed with status ${response.status}`);
  }
  return mediaSchema.parse(await response.json());
}

export async function deleteMedia(mediaId: string): Promise<void> {
  const response = await fetch(`${apiBaseUrl}/api/v1/media/${encodeURIComponent(mediaId)}`, {
    method: "DELETE",
    credentials: "include",
  });
  if (!response.ok) throw new Error(`Delete failed with status ${response.status}`);
}

export function createObservation(payload: {
  plant_id: string;
  observed_at: string;
  source: "manual" | "camera" | "import";
  note?: string;
}): Promise<Observation> {
  return request("/api/v1/observations", observationSchema, {
    method: "POST",
    body: JSON.stringify(payload),
  });
}

export function updateObservation(observationId: string, note: string): Promise<Observation> {
  return request(`/api/v1/observations/${observationId}`, observationSchema, {
    method: "PATCH",
    body: JSON.stringify({ note }),
  });
}
