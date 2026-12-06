// Đọc data/*.json (và archive/*.json) lúc build. Schema: docs/data-schema.md, schema/daily.schema.json.
import { existsSync, readFileSync } from "node:fs";
import { resolve } from "node:path";

export interface Item {
  id: string;
  title: string;
  url: string;
  source: string;
  category: "dev_news" | "ai_news" | "repo" | "paper" | "quant";
  published_at: string;
  score: number;
  metrics: Record<string, number>;
  tags: string[];
  summary: string;
  why_read?: string | null;
  related_lessons: string[];
  related_terms: string[];
  also_on: string[];
}

export interface SourceStatus {
  status: "ok" | "failed" | "skipped";
  count: number;
  error?: string | null;
  fetched_at?: string | null;
}

export interface DailyData {
  schema_version: number;
  date: string;
  generated_at: string;
  run: { run_id: string; trigger: string; duration_s: number; agent?: unknown };
  sources: Record<string, SourceStatus>;
  headline?: string[] | null;
  lesson_of_the_day?: string | null;
  sections: { dev_news: Item[]; ai_news: Item[]; repos: Item[]; papers: Item[]; quant?: Item[] }; // quant: file ngày cũ không có
  rising_repos: Item[];
}

interface Index {
  latest: string | null;
  days: { date: string; items: number; sources_failed: string[]; lesson?: string | null }[];
  archived_months?: string[];
}

// Chạy từ thư mục site/, nên "../data" là data/ ở gốc repo.
const dataDir = resolve(process.env.DATA_DIR ?? "../data");
const archiveDir = resolve(process.env.ARCHIVE_DIR ?? "../archive");

function readJson<T>(path: string): T | null {
  return existsSync(path) ? (JSON.parse(readFileSync(path, "utf-8")) as T) : null;
}

export function loadIndex(): Index {
  return readJson<Index>(resolve(dataDir, "index.json")) ?? { latest: null, days: [] };
}

/** Ngày mới nhất, hoặc null khi chưa có dữ liệu (site vẫn build được). */
export function loadLatest(): DailyData | null {
  const index = loadIndex();
  return index.latest ? loadDay(index.latest) : null;
}

/** Một ngày cụ thể: ưu tiên data/, rồi archive/YYYY-MM.json. */
export function loadDay(date: string): DailyData | null {
  const fresh = readJson<DailyData>(resolve(dataDir, `${date}.json`));
  if (fresh) return fresh;
  const bundle = readJson<{ days: Record<string, DailyData> }>(resolve(archiveDir, `${date.slice(0, 7)}.json`));
  return bundle?.days[date] ?? null;
}

/** Mọi ngày có thể xem (data/ và archive/), mới nhất trước. */
export function listAllDays(): { date: string; items: number; archived: boolean }[] {
  const index = loadIndex();
  const out = index.days.map((d) => ({ date: d.date, items: d.items, archived: false }));
  for (const month of index.archived_months ?? []) {
    const bundle = readJson<{ days: Record<string, DailyData> }>(resolve(archiveDir, `${month}.json`));
    for (const [date, day] of Object.entries(bundle?.days ?? {})) {
      const s = day.sections;
      out.push({ date, items: s.dev_news.length + s.ai_news.length + s.repos.length + s.papers.length + (s.quant?.length ?? 0), archived: true });
    }
  }
  return out.sort((a, b) => b.date.localeCompare(a.date));
}

/** Mọi ngày (data/ và archive/) dưới dạng bản ghi vận hành, cho số liệu ở /status (ADR-0010). */
export function loadOpsRecords(): { date: string; generated_at: string; trigger: string; sources: Record<string, string> }[] {
  return listAllDays()
    .map((d) => loadDay(d.date))
    .filter((d): d is DailyData => d !== null)
    .map((d) => ({
      date: d.date,
      generated_at: d.generated_at,
      trigger: d.run.trigger,
      sources: Object.fromEntries(Object.entries(d.sources).map(([k, v]) => [k, v.status])),
    }));
}

/** Trạng thái nguồn của `n` ngày gần nhất (mới nhất trước), để tính số ngày lỗi liên tiếp. */
export function loadRecentStatuses(n = 14): Record<string, string>[] {
  const out: Record<string, string>[] = [];
  for (const d of loadIndex().days.slice(0, n)) {
    const day = loadDay(d.date);
    if (day) out.push(Object.fromEntries(Object.entries(day.sources).map(([k, v]) => [k, v.status])));
  }
  return out;
}

export interface PaperRef {
  id: string;
  title: string;
  url: string;
  summary: string;
  source: string;
  date: string;
  domain: "ai" | "quant";
}

/** Paper của `n` ngày gần nhất (paper AI và arXiv q-fin), mới nhất trước, không trùng. Dùng cho "Đào sâu paper này". */
export function loadRecentPapers(n = 7): PaperRef[] {
  const out: PaperRef[] = [];
  const seen = new Set<string>();
  for (const d of loadIndex().days.slice(0, n)) {
    const day = loadDay(d.date);
    if (!day) continue;
    const items = [
      ...day.sections.papers.map((i) => ({ i, domain: "ai" as const })),
      ...(day.sections.quant ?? []).filter((i) => i.source === "arxiv_quant").map((i) => ({ i, domain: "quant" as const })),
    ];
    for (const { i, domain } of items) {
      if (seen.has(i.id)) continue;
      seen.add(i.id);
      out.push({ id: i.id, title: i.title, url: i.url, summary: i.summary, source: i.source, date: day.date, domain });
    }
  }
  return out;
}

export const SOURCE_LABEL: Record<string, string> = {
  hackernews: "Hacker News",
  lobsters: "Lobsters",
  devto: "dev.to",
  github: "GitHub",
  arxiv: "arXiv",
  hf_papers: "HF Daily Papers",
  "rss:openai": "OpenAI",
  "rss:deepmind": "Google DeepMind",
  "rss:google-research": "Google Research",
  "rss:google-ai": "Google AI",
  "rss:huggingface": "Hugging Face",
  "rss:pytorch": "PyTorch",
  "rss:mistral": "Mistral",
  "rss:nvidia": "NVIDIA",
  "rss:meta-engineering": "Meta Engineering",
  "rss:aws-ml": "AWS ML",
  arxiv_quant: "arXiv q-fin",
  github_quant: "GitHub (quant)",
  "rss:quantocracy": "Quantocracy",
  "rss:quantpedia": "Quantpedia",
  "rss:quantinsti": "QuantInsti",
};

export function sourceLabel(source: string): string {
  // Nguồn lạ vẫn hiển thị được: bỏ tiền tố "rss:".
  return SOURCE_LABEL[source] ?? source.replace(/^rss:/, "");
}

const fmt = new Intl.DateTimeFormat("vi-VN", { dateStyle: "full", timeZone: "Asia/Ho_Chi_Minh" });

export function formatDate(iso: string): string {
  return fmt.format(new Date(`${iso}T12:00:00+07:00`));
}

const fmtTime = new Intl.DateTimeFormat("vi-VN", {
  year: "numeric",
  month: "2-digit",
  day: "2-digit",
  hour: "2-digit",
  minute: "2-digit",
  hourCycle: "h23",
  timeZone: "Asia/Ho_Chi_Minh",
});

/** "06:07 03/12/2026" (giờ Việt Nam). */
export function formatDateTime(iso: string): string {
  const p = Object.fromEntries(fmtTime.formatToParts(new Date(iso)).map((x) => [x.type, x.value]));
  return `${p.hour}:${p.minute} ${p.day}/${p.month}/${p.year}`;
}
