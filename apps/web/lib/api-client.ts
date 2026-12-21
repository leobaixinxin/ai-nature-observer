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

export type HealthResponse = z.infer<typeof healthResponseSchema>;
export type Plant = z.infer<typeof plantSchema>;
export type Observation = z.infer<typeof observationSchema>;

async function request<T>(path: string, schema: z.ZodType<T>, init?: RequestInit): Promise<T> {
  const response = await fetch(`${apiBaseUrl}${path}`, {
    headers: { "Content-Type": "application/json", ...init?.headers },
    ...init,
  });

  if (!response.ok) {
    const detail = await response.text();
    throw new Error(detail || `API request failed with status ${response.status}`);
  }

  return schema.parse(await response.json());
}

export async function getPlant(plantId: string, signal?: AbortSignal): Promise<Plant | null> {
  const response = await fetch(`${apiBaseUrl}/api/v1/plants/${encodeURIComponent(plantId)}`, {
    signal,
    cache: "no-store",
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

export function getObservations(plantId?: string, signal?: AbortSignal): Promise<Observation[]> {
  const query = plantId ? `?plant_id=${encodeURIComponent(plantId)}` : "";
  return request(`/api/v1/observations${query}`, z.array(observationSchema), {
    signal,
    cache: "no-store",
  });
}

export function getRecentObservations(plantId: string, limit = 5): Promise<Observation[]> {
  const query = new URLSearchParams({ plant_id: plantId, limit: String(limit) });
  return request(`/api/v1/observations?${query}`, z.array(observationSchema), {
    cache: "no-store",
  });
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
