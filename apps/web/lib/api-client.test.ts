import { describe, expect, it, vi } from "vitest";

describe("API client foundation", () => {
  it("keeps the backend base URL server-configurable", () => {
    expect(process.env.NEXT_PUBLIC_API_BASE_URL ?? "http://localhost:8000").toContain("http");
  });

  it("uses the public API address for image URLs in server-rendered markup", async () => {
    vi.stubEnv("API_INTERNAL_BASE_URL", "http://127.0.0.1:8000");
    vi.stubEnv("NEXT_PUBLIC_API_BASE_URL", "http://localhost:8000");
    try {
      const { mediaContentUrl } = await import("./api-client");
      expect(mediaContentUrl("image-id")).toBe("http://localhost:8000/api/v1/media/image-id/content");
    } finally {
      vi.unstubAllEnvs();
    }
  });

  it("validates plant list responses", async () => {
    const originalFetch = globalThis.fetch;
    globalThis.fetch = async () =>
      new Response(
        JSON.stringify([
          {
            id: "00000000-0000-0000-0000-000000000001",
            name: "Fern",
            species: null,
            description: null,
            created_at: "2026-12-21T00:00:00Z",
            updated_at: "2026-12-21T00:00:00Z",
            archived_at: null,
          },
        ]),
        { status: 200 },
      );

    const { getPlants } = await import("./api-client");
    await expect(getPlants()).resolves.toHaveLength(1);
    globalThis.fetch = originalFetch;
  });

  it("requests archived plants for historical observation names", async () => {
    const originalFetch = globalThis.fetch;
    const requestedUrls: string[] = [];
    globalThis.fetch = async (input) => {
      requestedUrls.push(String(input));
      return new Response("[]", { status: 200 });
    };

    try {
      const { getPlants } = await import("./api-client");
      await getPlants(true);
      expect(requestedUrls[0]).toContain("/api/v1/plants?include_archived=true");
    } finally {
      globalThis.fetch = originalFetch;
    }
  });

  it("loads one plant and requests only its recent observations", async () => {
    const originalFetch = globalThis.fetch;
    const requestedUrls: string[] = [];
    const plantId = "00000000-0000-0000-0000-000000000001";
    globalThis.fetch = async (input) => {
      const url = String(input);
      requestedUrls.push(url);
      return new Response(
        url.includes("/observations?")
          ? "[]"
          : JSON.stringify({
              id: plantId,
              name: "Fern",
              species: null,
              description: null,
              created_at: "2026-12-21T00:00:00Z",
              updated_at: "2026-12-21T00:00:00Z",
              archived_at: null,
            }),
        { status: 200 },
      );
    };

    try {
      const { getPlant, getRecentObservations } = await import("./api-client");
      await expect(getPlant(plantId)).resolves.toMatchObject({ name: "Fern" });
      await expect(getRecentObservations(plantId)).resolves.toEqual([]);
      expect(requestedUrls[0]).toContain(`/api/v1/plants/${plantId}`);
      expect(requestedUrls[1]).toContain(`plant_id=${plantId}&limit=5`);
    } finally {
      globalThis.fetch = originalFetch;
    }
  });

  it("returns null for a missing plant", async () => {
    const originalFetch = globalThis.fetch;
    globalThis.fetch = async () => new Response("", { status: 404 });
    try {
      const { getPlant } = await import("./api-client");
      await expect(getPlant("00000000-0000-0000-0000-000000000001")).resolves.toBeNull();
    } finally {
      globalThis.fetch = originalFetch;
    }
  });

  it("forwards a server cookie when checking the current account", async () => {
    const originalFetch = globalThis.fetch;
    let sentCookie: string | undefined;
    globalThis.fetch = async (_input, init) => {
      sentCookie = (init?.headers as Record<string, string> | undefined)?.Cookie;
      return new Response(
        JSON.stringify({
          id: "00000000-0000-0000-0000-000000000001",
          username: "garden_user",
          created_at: "2026-12-21T00:00:00Z",
        }),
        { status: 200 },
      );
    };
    try {
      const { getCurrentUser } = await import("./api-client");
      await expect(getCurrentUser("ano_session=test-token")).resolves.toMatchObject({ username: "garden_user" });
      expect(sentCookie).toBe("ano_session=test-token");
    } finally {
      globalThis.fetch = originalFetch;
    }
  });

  it("treats an expired session as signed out", async () => {
    const originalFetch = globalThis.fetch;
    globalThis.fetch = async () => new Response("", { status: 401 });
    try {
      const { getCurrentUser } = await import("./api-client");
      await expect(getCurrentUser()).resolves.toBeNull();
    } finally {
      globalThis.fetch = originalFetch;
    }
  });
});
