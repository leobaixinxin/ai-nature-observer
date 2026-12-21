import { renderToStaticMarkup } from "react-dom/server";
import { describe, expect, it, vi } from "vitest";

import LoginPage from "./page";

vi.mock("next/navigation", () => ({ useRouter: () => ({ replace: vi.fn(), refresh: vi.fn() }) }));

describe("login page", () => {
  it("shows username, password, and account creation entry", () => {
    const html = renderToStaticMarkup(<LoginPage />);
    expect(html).toContain("Username");
    expect(html).toContain("Password");
    expect(html).toContain("Create an account");
  });
});
