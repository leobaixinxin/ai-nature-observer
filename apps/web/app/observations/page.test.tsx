import { renderToStaticMarkup } from "react-dom/server";
import { describe, expect, it, vi } from "vitest";

import ObservationsPage from "./page";

vi.mock("next/navigation", () => ({ useRouter: () => ({ replace: vi.fn(), push: vi.fn() }) }));

describe("observation creation", () => {
  it("shows the image upload field alongside the new observation form", () => {
    const html = renderToStaticMarkup(<ObservationsPage />);

    expect(html).toContain("Plant image (optional)");
    expect(html).toContain('accept="image/jpeg,image/png,image/webp"');
    expect(html).toContain("JPEG, PNG, or WebP, up to 10 MB.");
  });
});
