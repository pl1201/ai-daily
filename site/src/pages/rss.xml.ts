// RSS của chính trang này: tin nổi bật của 7 ngày gần nhất. Link luôn trỏ về bài gốc.
import type { APIContext } from "astro";
import { loadDay, loadIndex, sourceLabel, type Item } from "../lib/data";

const esc = (s: string) =>
  s.replaceAll("&", "&amp;").replaceAll("<", "&lt;").replaceAll(">", "&gt;").replaceAll('"', "&quot;");

export async function GET(context: APIContext) {
  const site = new URL(import.meta.env.BASE_URL, context.site ?? "https://pl1201.github.io").toString();
  const days = loadIndex().days.slice(0, 7);
  const entries: { day: string; item: Item }[] = [];
  for (const d of days) {
    const day = loadDay(d.date);
    if (!day) continue;
    const s = day.sections;
    const top = [...s.ai_news, ...s.dev_news, ...s.papers, ...s.repos].sort((a, b) => b.score - a.score).slice(0, 12);
    entries.push(...top.map((item) => ({ day: d.date, item })));
  }

  const items = entries
    .map(({ day, item }) => {
      const desc = `${sourceLabel(item.source)}${item.summary ? " · " + item.summary : ""}`;
      return `    <item>
      <title>${esc(item.title)}</title>
      <link>${esc(item.url)}</link>
      <guid isPermaLink="false">${esc(`${day}:${item.id}`)}</guid>
      <pubDate>${new Date(item.published_at).toUTCString()}</pubDate>
      <category>${esc(item.category)}</category>
      <description>${esc(desc)}</description>
    </item>`;
    })
    .join("\n");

  const body = `<?xml version="1.0" encoding="UTF-8"?>
<rss version="2.0">
  <channel>
    <title>Học mỗi ngày</title>
    <link>${esc(site)}</link>
    <description>Tin dev và AI, repo mới, paper mới. Tự động cập nhật mỗi ngày lúc 7h sáng (giờ Việt Nam).</description>
    <language>vi</language>
${items}
  </channel>
</rss>
`;
  return new Response(body, { headers: { "content-type": "application/rss+xml; charset=utf-8" } });
}
