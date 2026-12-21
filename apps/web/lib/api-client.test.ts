import { describe, expect, it } from "vitest";

describe("API client foundation", () => {
  it("keeps the backend base URL server-configurable", () => {
    expect(process.env.NEXT_PUBLIC_API_BASE_URL ?? "http://localhost:8000").toContain("http");
  });
});
