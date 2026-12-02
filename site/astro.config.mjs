import { defineConfig } from "astro/config";
import remarkBaseLinks from "./plugins/remark-base-links.mjs";
import rehypeKatex from "rehype-katex";
import remarkMath from "remark-math";
import rehypeLessonStructure from "./plugins/rehype-lesson-structure.mjs";
import rehypeProblemSections from "./plugins/rehype-problem-sections.mjs";
import remarkMermaid from "./plugins/remark-mermaid.mjs";

// Đổi tên tài khoản/repo thì sửa ở đây (xem docs/decisions/ADR-0001).
// SITE_BASE=/ khi chạy local nếu muốn; mặc định là đường dẫn của GitHub Pages.
const base = process.env.SITE_BASE ?? "/ai-daily";

export default defineConfig({
  site: process.env.SITE_URL ?? "https://pl1201.github.io",
  base,
  trailingSlash: "ignore",
  build: { format: "directory" },
  markdown: {
    remarkPlugins: [remarkMath, remarkMermaid, [remarkBaseLinks, { base }]],
    rehypePlugins: [[rehypeKatex, { strict: "ignore" }], rehypeProblemSections, rehypeLessonStructure],
    shikiConfig: { themes: { light: "github-light-high-contrast", dark: "github-dark-high-contrast" }, wrap: true },
  },
});
