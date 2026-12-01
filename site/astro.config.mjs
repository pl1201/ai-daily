import { defineConfig } from "astro/config";

// Đổi tên tài khoản/repo thì sửa ở đây (xem docs/decisions/ADR-0001).
// SITE_BASE=/ khi chạy local nếu muốn; mặc định là đường dẫn của GitHub Pages.
export default defineConfig({
  site: process.env.SITE_URL ?? "https://pl1201.github.io",
  base: process.env.SITE_BASE ?? "/ai-daily",
  trailingSlash: "ignore",
  build: { format: "directory" },
});
