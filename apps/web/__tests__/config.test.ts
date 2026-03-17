import { afterEach, describe, expect, it, vi } from "vitest";

afterEach(() => {
  vi.unstubAllEnvs();
});

describe("api config", () => {
  it("defaults to same-origin when env is unset", async () => {
    vi.resetModules();
    vi.stubEnv("NEXT_PUBLIC_API_BASE_URL", "");
    const { getApiBaseUrl } = await import("@/lib/config");
    expect(getApiBaseUrl()).toBe("");
  });

  it("removes trailing slash from configured base url", async () => {
    vi.resetModules();
    vi.stubEnv("NEXT_PUBLIC_API_BASE_URL", "https://api.goat.test/");
    const { getApiBaseUrl } = await import("@/lib/config");
    expect(getApiBaseUrl()).toBe("https://api.goat.test");
  });
});
