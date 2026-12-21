import { renderToStaticMarkup } from "react-dom/server";
import { describe, expect, it, vi } from "vitest";

import type { Observation, Plant } from "../../lib/api-client";
import { PlantDetail } from "./plant-detail";

vi.mock("next/navigation", () => ({ useRouter: () => ({ replace: vi.fn(), refresh: vi.fn() }) }));

const plant: Plant = {
  id: "00000000-0000-0000-0000-000000000001",
  name: "Balcony fern",
  species: "Nephrolepis exaltata",
  description: "North-facing pot",
  created_at: "2026-12-01T00:00:00Z",
  updated_at: "2026-12-01T00:00:00Z",
  archived_at: null,
};

const observation: Observation = {
  id: "00000000-0000-0000-0000-000000000002",
  plant_id: plant.id,
  observed_at: "2026-12-21T08:30:00Z",
  source: "manual",
  note: "Two new leaves",
  created_at: "2026-12-21T08:30:00Z",
};

describe("plant detail", () => {
  it("shows plant details and its recent observation", () => {
    const html = renderToStaticMarkup(<PlantDetail plant={plant} observations={[observation]} username="garden_user" />);

    expect(html).toContain("Balcony fern");
    expect(html).toContain("Nephrolepis exaltata");
    expect(html).toContain("Two new leaves");
    expect(html).toContain('dateTime="2026-12-21T08:30:00Z"');
    expect(html).toContain("New observation");
    expect(html).toContain(`/observations?plant_id=${plant.id}`);
    expect(html).toContain("garden_user</strong>");
  });

  it("keeps archived plant history visible without offering a new observation", () => {
    const html = renderToStaticMarkup(
      <PlantDetail plant={{ ...plant, archived_at: "2026-12-22T00:00:00Z" }} observations={[observation]} username="garden_user" />,
    );

    expect(html).toContain("Archived");
    expect(html).toContain("Two new leaves");
    expect(html).not.toContain("New observation");
  });

  it("distinguishes empty history from a failed history request", () => {
    const empty = renderToStaticMarkup(<PlantDetail plant={plant} observations={[]} username="garden_user" />);
    const failed = renderToStaticMarkup(<PlantDetail plant={plant} observations={[]} username="garden_user" historyUnavailable />);

    expect(empty).toContain("No observations for this plant yet.");
    expect(failed).toContain("Observation history is temporarily unavailable.");
    expect(failed).not.toContain("No observations for this plant yet.");
  });
});
