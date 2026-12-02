// Thi thử: chọn câu có trọng số, đọc đáp án người dùng nhập, chấm. Thuần hàm, `rand` được tiêm vào để test.
import type { MockConfig } from "./quant-plan.ts";
import { cardId, wrongProblems, type QuantState } from "./quant-state.ts";

export interface ProblemMeta {
  slug: string;
  title: string;
  topic: string;
  difficulty: number;
  target_minutes: number;
  answer_value: number;
}

/** Bộ sinh số ngẫu nhiên có seed (mulberry32). Dùng cho test và để đề thi thử tái hiện được từ `id`. */
export function mulberry32(seed: number): () => number {
  let a = seed >>> 0;
  return () => {
    a = (a + 0x6d2b79f5) >>> 0;
    let t = a;
    t = Math.imul(t ^ (t >>> 15), t | 1);
    t ^= t + Math.imul(t ^ (t >>> 7), t | 61);
    return ((t ^ (t >>> 14)) >>> 0) / 4294967296;
  };
}

/** Trọng số = trọng số chủ đề × (bài từng sai) × (thẻ đến hạn) × (chưa làm). */
export function weightOf(p: ProblemMeta, cfg: MockConfig, state: QuantState, today: string, wrong: Set<string>): number {
  let w = cfg.topic_weights[p.topic] ?? 1;
  const attempts = state.problems[p.slug] ?? [];
  if (wrong.has(p.slug)) w *= cfg.wrong_boost;
  const card = state.cards[cardId(p.slug)];
  if (card && card.due <= today) w *= cfg.due_boost;
  if (attempts.length === 0) w *= cfg.unseen_boost;
  return w;
}

/**
 * Chọn k bài không lặp, xác suất theo trọng số (Efraimidis–Spirakis: khóa = u^(1/w), lấy k khóa lớn nhất).
 * Kho ít hơn số câu yêu cầu thì lấy hết.
 */
export function pickMock(problems: ProblemMeta[], cfg: MockConfig, state: QuantState, today: string, rand: () => number): string[] {
  const wrong = wrongProblems(state);
  const keyed = problems.map((p) => {
    const w = weightOf(p, cfg, state, today, wrong);
    return { slug: p.slug, key: Math.pow(Math.max(rand(), Number.MIN_VALUE), 1 / w) };
  });
  keyed.sort((a, b) => b.key - a.key || a.slug.localeCompare(b.slug));
  return keyed.slice(0, Math.min(cfg.questions, keyed.length)).map((k) => k.slug);
}

/** Đọc số từ ô nhập: "0.25", "0,25", "1/4", "1 / 4", "25%", "-3". Không đọc được thì null. */
export function parseAnswer(input: string): number | null {
  const s = input.trim().replace(/\s+/g, "").replace(",", ".");
  if (s === "") return null;
  const frac = /^(-?\d+(?:\.\d+)?)\/(-?\d+(?:\.\d+)?)$/.exec(s);
  if (frac) {
    const d = Number(frac[2]);
    return d === 0 ? null : Number(frac[1]) / d;
  }
  const pct = /^(-?\d+(?:\.\d+)?)%$/.exec(s);
  if (pct) return Number(pct[1]) / 100;
  return /^-?\d+(?:\.\d+)?(?:e-?\d+)?$/i.test(s) ? Number(s) : null;
}

/** Đúng nếu lệch không quá 0,5% giá trị đáp án hoặc 0,0005 (lấy số lớn hơn): chấp nhận làm tròn 3-4 chữ số. */
export function answerMatches(input: string, expected: number): boolean {
  const x = parseAnswer(input);
  if (x === null) return false;
  return Math.abs(x - expected) <= Math.max(0.005 * Math.abs(expected), 0.0005);
}

export const mockStats = (answers: { correct: boolean }[]) => ({
  score: answers.filter((a) => a.correct).length,
  total: answers.length,
});

/** Mục tiêu đã đến hạn áp dụng chưa (từ `target_from`), và lần thi gần nhất có đạt không. */
export function targetStatus(cfg: MockConfig, today: string, last: { score: number; total: number } | null) {
  const active = today >= cfg.target_from;
  const met = last !== null && last.total > 0 && (last.score / last.total) * cfg.questions >= cfg.target_score;
  return { active, met, text: `từ ${cfg.target_from}: đúng từ ${cfg.target_score}/${cfg.questions}` };
}
