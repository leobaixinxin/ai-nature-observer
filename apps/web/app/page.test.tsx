import { renderToStaticMarkup } from "react-dom/server";
import { afterEach, beforeEach, describe, expect, it, vi } from "vitest";

import { getObservations } from "../lib/api-client";
import { requireServerUser } from "../lib/server-auth";
import DashboardPage from "./page";

vi.mock("../lib/api-client", () => ({ getObservations: vi.fn() }));
vi.mock("../lib/server-auth", () => ({ requireServerUser: vi.fn() }));
vi.mock("next/navigation", () => ({ useRouter: () => ({ replace: vi.fn(), refresh: vi.fn() }) }));

beforeEach(() => {
  vi.mocked(requireServerUser).mockResolvedValue({
    cookieHeader: "ano_session=test",
    user: { id: "00000000-0000-0000-0000-000000000003", username: "garden_user", created_at: "2026-12-21T00:00:00Z" },
  });
});

afterEach(() => {
  vi.restoreAllMocks();
});

describe("dashboard observation metric", () => {
  it("shows the number of records returned by the API", async () => {
    vi.mocked(getObservations).mockResolvedValue([
      {
        id: "00000000-0000-0000-0000-000000000001",
        plant_id: "00000000-0000-0000-0000-000000000002",
        observed_at: "2026-12-21T00:00:00Z",
        source: "manual",
        note: null,
        created_at: "2026-12-21T00:00:00Z",
      },
    ]);

    const html = renderToStaticMarkup(await DashboardPage());

    expect(html).toContain("Observations");
    expect(html).toContain("Recorded observations");
    expect(html).toMatch(/Observations<\/p><p[^>]*>1<\/p>/);
    expect(html).toContain("Upload a plant image");
    expect(html).toContain('href="/observations"');
    expect(html).toContain("Signed in as <strong");
    expect(html).toContain("garden_user</strong>");
  });

  it("does not show zero when the API cannot be reached", async () => {
    vi.mocked(getObservations).mockRejectedValue(new Error("connection refused"));
    vi.spyOn(console, "error").mockImplementation(() => {});

    const html = renderToStaticMarkup(await DashboardPage());

    expect(html).toContain("Unavailable");
    expect(html).toContain("Could not load records");
  });
});
