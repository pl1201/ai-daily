// Số liệu vận hành (ADR-0010, việc 5): tính từ chính các file ngày, không tốn công thu thập thêm.
import { addDays } from "./sm2.ts";

export interface DayRecord {
  date: string; // ngày VN của bản tin
  generated_at: string; // ISO UTC
  trigger: string; // schedule | manual | local
  sources: Record<string, string>; // tên nguồn -> ok | failed | skipped
}

/** Lượt đầu tiên mỗi sáng: 07:07 giờ VN = 00:07 UTC của chính ngày đó. Giống UPDATE_SLOTS_VN[0]. */
const FIRST_SLOT_UTC = "00:07:00Z";

export function opsMetrics(days: DayRecord[]) {
  const sorted = [...days].sort((a, b) => a.date.localeCompare(b.date));
  const dates = new Set(sorted.map((d) => d.date));
  const missing: string[] = [];
  if (sorted.length) {
    for (let d = sorted[0].date; d <= sorted[sorted.length - 1].date; d = addDays(d, 1)) if (!dates.has(d)) missing.push(d);
  }
  let streak = 0;
  if (sorted.length) for (let d = sorted[sorted.length - 1].date; dates.has(d); d = addDays(d, -1)) streak++;

  const delays = sorted
    .filter((d) => d.trigger === "schedule")
    .map((d) => Math.round((Date.parse(d.generated_at) - Date.parse(`${d.date}T${FIRST_SLOT_UTC}`)) / 60000))
    .filter((m) => Number.isFinite(m) && m >= 0);
  const sortedDelays = [...delays].sort((a, b) => a - b);
  const median = sortedDelays.length ? sortedDelays[Math.floor((sortedDelays.length - 1) / 2)] : null;

  const perSource: Record<string, { ok: number; failed: number }> = {};
  for (const d of sorted) {
    for (const [name, status] of Object.entries(d.sources)) {
      const s = (perSource[name] ??= { ok: 0, failed: 0 });
      if (status === "ok") s.ok++;
      else if (status === "failed") s.failed++;
    }
  }
  const sources = Object.entries(perSource)
    .map(([name, s]) => ({ name, ...s, rate: s.ok + s.failed ? s.ok / (s.ok + s.failed) : null }))
    .sort((a, b) => (a.rate ?? 1) - (b.rate ?? 1) || a.name.localeCompare(b.name));

  return {
    days: sorted.length,
    span: sorted.length ? sorted.length + missing.length : 0,
    missing,
    streak,
    scheduled: delays.length,
    manual: sorted.filter((d) => d.trigger !== "schedule").length,
    delayMedian: median,
    delayMax: sortedDelays.length ? sortedDelays[sortedDelays.length - 1] : null,
    sources,
  };
}

/** 125 -> "2 giờ 5 phút" */
export function fmtMinutes(m: number | null): string {
  if (m === null) return "chưa có";
  const h = Math.floor(m / 60);
  return h ? `${h} giờ ${m % 60} phút` : `${m} phút`;
}
