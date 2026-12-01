// Đọc data/*.json lúc build. Schema: docs/data-schema.md, schema/daily.schema.json.
import { existsSync, readFileSync } from "node:fs";
import { resolve } from "node:path";

export interface Item {
  id: string;
  title: string;
  url: string;
  source: string;
  category: "dev_news" | "ai_news" | "repo" | "paper";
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
  sections: { dev_news: Item[]; ai_news: Item[]; repos: Item[]; papers: Item[] };
  rising_repos: Item[];
}

interface Index {
  latest: string | null;
  days: { date: string; items: number; sources_failed: string[] }[];
}

// Chạy từ thư mục site/, nên "../data" là data/ ở gốc repo.
const dataDir = resolve(process.env.DATA_DIR ?? "../data");

function readJson<T>(file: string): T | null {
  const path = resolve(dataDir, file);
  return existsSync(path) ? (JSON.parse(readFileSync(path, "utf-8")) as T) : null;
}

/** Ngày mới nhất, hoặc null khi chưa có dữ liệu (site vẫn build được). */
export function loadLatest(): DailyData | null {
  const index = readJson<Index>("index.json");
  return index?.latest ? readJson<DailyData>(`${index.latest}.json`) : null;
}

export function loadIndex(): Index {
  return readJson<Index>("index.json") ?? { latest: null, days: [] };
}

export const SOURCE_LABEL: Record<string, string> = {
  hackernews: "Hacker News",
  github: "GitHub",
};

export function sourceLabel(source: string): string {
  return SOURCE_LABEL[source] ?? source;
}

const fmt = new Intl.DateTimeFormat("vi-VN", {
  dateStyle: "full",
  timeZone: "Asia/Ho_Chi_Minh",
});

export function formatDate(iso: string): string {
  return fmt.format(new Date(`${iso}T12:00:00+07:00`));
}

const fmtTime = new Intl.DateTimeFormat("vi-VN", {
  dateStyle: "short",
  timeStyle: "short",
  timeZone: "Asia/Ho_Chi_Minh",
});

export function formatDateTime(iso: string): string {
  return fmtTime.format(new Date(iso));
}
