import { defineConfig } from "@playwright/test";

/**
 * تست‌های End-to-End روی یک سیستم در حال اجرا (Backend + Frontend).
 * پیش‌فرض: `npm run dev` روی 5173 و Django روی 8000 با مدیر کل ساخته‌شده توسط `bootstrap`.
 * متغیرها: E2E_BASE_URL، E2E_ADMIN_USERNAME، E2E_ADMIN_PASSWORD، E2E_CHROME (مسیر Chrome نصب‌شده، اختیاری).
 */
export default defineConfig({
  testDir: "./e2e",
  fullyParallel: false,
  workers: 1,
  retries: 0,
  reporter: [["list"]],
  use: {
    baseURL: process.env.E2E_BASE_URL ?? "http://localhost:5173",
    locale: "fa-IR",
    timezoneId: "Asia/Tehran",
    viewport: { width: 1366, height: 860 },
    ignoreHTTPSErrors: process.env.E2E_IGNORE_HTTPS_ERRORS === "1",
    screenshot: "only-on-failure",
    trace: "retain-on-failure",
    launchOptions: process.env.E2E_CHROME ? { executablePath: process.env.E2E_CHROME } : {},
  },
});
