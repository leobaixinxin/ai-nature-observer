import { renderToStaticMarkup } from "react-dom/server";
import { describe, expect, it, vi } from "vitest";

import type { MediaAsset, Observation, Plant } from "../../lib/api-client";
import { ObservationDetail } from "./observation-detail";

vi.mock("next/navigation", () => ({ useRouter: () => ({ replace: vi.fn(), refresh: vi.fn() }) }));

const plant: Plant = {
  id: "00000000-0000-0000-0000-000000000001",
  name: "Fern",
  species: null,
  description: null,
  created_at: "2026-12-21T00:00:00Z",
  updated_at: "2026-12-21T00:00:00Z",
  archived_at: null,
};

const observation: Observation = {
  id: "00000000-0000-0000-0000-000000000002",
  plant_id: plant.id,
  observed_at: "2026-12-21T08:30:00Z",
  source: "camera",
  note: "New leaf",
  created_at: "2026-12-21T08:30:00Z",
};

const media: MediaAsset = {
  id: "00000000-0000-0000-0000-000000000003",
  observation_id: observation.id,
  mime_type: "image/png",
  file_size: 2048,
  width: 300,
  height: 200,
  checksum: "checksum",
  created_at: "2026-12-21T08:30:00Z",
};

describe("observation detail", () => {
  it("shows stored image metadata and a private preview URL", () => {
    const html = renderToStaticMarkup(
      <ObservationDetail observation={observation} plant={plant} initialMedia={[media]} username="garden_user" />,
    );

    expect(html).toContain("New leaf");
    expect(html).toContain("300 × 200");
    expect(html).toContain(`/api/v1/media/${media.id}/content`);
    expect(html).toContain("Delete image");
    expect(html).toContain("garden_user</strong>");
  });

  it("shows an empty image state", () => {
    const html = renderToStaticMarkup(
      <ObservationDetail observation={observation} plant={plant} initialMedia={[]} username="garden_user" />,
    );
    expect(html).toContain("No images uploaded yet.");
  });

  it("offers one upload button that opens the file picker", () => {
    const html = renderToStaticMarkup(
      <ObservationDetail observation={observation} plant={plant} initialMedia={[]} username="garden_user" />,
    );

    expect(html).toContain('aria-label="Select image to upload"');
    expect(html).toContain('type="file"');
    expect(html).toContain("Upload image</button>");
    expect(html).not.toContain("Choose image");
  });
});
