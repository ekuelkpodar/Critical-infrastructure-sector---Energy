import { defineConfig, devices } from "@playwright/test";

const baseURL = process.env.ATLAS_E2E_URL ?? "http://localhost:3000";
// Optional: point at a specific Chromium binary (e.g. a preinstalled one whose version differs from @playwright/test).
const executablePath = process.env.ATLAS_E2E_CHROMIUM;
const launch = executablePath ? { launchOptions: { executablePath } } : {};

// Runs against the local stack. If nothing is listening, Playwright starts the API and the web app itself.
export default defineConfig({
  testDir: ".",
  timeout: 60_000,
  expect: { timeout: 15_000 },
  fullyParallel: true,
  workers: 3,
  retries: process.env.CI ? 1 : 0,
  reporter: [["list"]],
  outputDir: "../../test-results",
  use: { baseURL, trace: "retain-on-failure", ...launch, ...(process.env.CI ? {} : { channel: "chrome" }) },
  projects: [
    { name: "desktop", use: { ...devices["Desktop Chrome"], ...launch, ...(process.env.CI ? {} : { channel: "chrome" }) }, testIgnore: /mobile\.spec\.ts/ },
    { name: "mobile", use: { ...devices["Pixel 7"], ...launch, ...(process.env.CI ? {} : { channel: "chrome" }) }, testMatch: /mobile\.spec\.ts/ },
  ],
  webServer: [
    // Every request reaches the API from the one Next server, so three parallel browsers share a single per-IP bucket.
    // The default (240/min) is sized for one person's browsing, not a test suite; raise it for the API this config starts.
    { command: "uv run atlas serve", url: "http://127.0.0.1:8000/api/health", reuseExistingServer: true, cwd: "../..", timeout: 120_000,
      env: { ATLAS_RATE_LIMIT_PER_MINUTE: process.env.ATLAS_RATE_LIMIT_PER_MINUTE ?? "6000" } },
    { command: "pnpm dev:web", url: baseURL, reuseExistingServer: true, cwd: "../..", timeout: 180_000 },
  ],
});
