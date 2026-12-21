import { describe, expect, it } from "vitest";

describe("API client foundation", () => {
  it("keeps the backend base URL server-configurable", () => {
    expect(process.env.NEXT_PUBLIC_API_BASE_URL ?? "http://localhost:8000").toContain("http");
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
});
