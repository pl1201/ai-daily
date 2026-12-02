// Lịch học: PHẢI giống crawler/lessons.py::schedule (đối chiếu bằng tests/golden/schedule.json).

export const TRACKS = [
  "ai-ml-foundations",
  "llm-engineering",
  "evaluation-stats",
  "inference-optimization",
  "mlops",
  "devops-sre",
  "linux-networking",
] as const;

/** Track Quant: có bài học nhưng không vào lịch xoay vòng hằng ngày (ADR-0006). Giống crawler/lessons.py::QUANT_TRACKS. */
export const QUANT_TRACKS = [
  "quant-probability",
  "quant-statistics",
  "quant-finance",
  "quant-brain",
  "quant-interview",
] as const;
export const ALL_TRACKS = [...TRACKS, ...QUANT_TRACKS] as const;

export const TRACK_LABEL: Record<string, string> = {
  "ai-ml-foundations": "AI/ML nền tảng",
  "llm-engineering": "LLM engineering",
  "evaluation-stats": "Đánh giá và thống kê",
  "inference-optimization": "Tối ưu inference",
  mlops: "MLOps",
  "devops-sre": "DevOps/SRE",
  "linux-networking": "Linux và networking",
  "quant-probability": "Xác suất cho phỏng vấn",
  "quant-statistics": "Thống kê cho quant",
  "quant-finance": "Tài chính định lượng",
  "quant-brain": "Alpha trên BRAIN",
  "quant-interview": "Chuẩn bị phỏng vấn",
};

export interface LessonRef {
  slug: string;
  track: string;
  order: number;
}

const EPOCH_MS = Date.UTC(2026, 0, 1);

export function dayNumber(day: string): number {
  const [y, m, d] = day.split("-").map(Number);
  return Math.round((Date.UTC(y, m - 1, d) - EPOCH_MS) / 86_400_000);
}

export function schedule(lessons: LessonRef[], day: string, tracks?: string[] | null): string | null {
  const byTrack = new Map<string, LessonRef[]>();
  for (const l of [...lessons].sort((a, b) => a.order - b.order)) {
    byTrack.set(l.track, [...(byTrack.get(l.track) ?? []), l]);
  }
  const active = TRACKS.filter((t) => byTrack.has(t) && (!tracks || tracks.length === 0 || tracks.includes(t)));
  if (active.length === 0) return null;
  const n = dayNumber(day);
  const mod = (a: number, b: number) => ((a % b) + b) % b; // Python-style, đúng cả khi n < 0
  const track = active[mod(n, active.length)];
  const pool = byTrack.get(track)!;
  return pool[mod(Math.floor(n / active.length), pool.length)].slug;
}

/** Ngày hôm nay theo giờ Việt Nam (UTC+7), định dạng YYYY-MM-DD. */
export function todayVN(now: Date = new Date()): string {
  return new Date(now.getTime() + 7 * 3_600_000).toISOString().slice(0, 10);
}
