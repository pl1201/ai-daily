// Trạng thái Quant trong localStorage, TÁCH khỏi `ai-daily:v1` (phần AI/Ops). Thiết kế: docs/quant.md.
// Dữ liệu cá nhân (nhất là nhật ký alpha) KHÔNG BAO GIỜ vào repo (repo public). Chỉ export ra file của bạn.
import { newCard, review, type Card } from "./sm2.ts";
import { safeStorage } from "./state.ts";
import { weekStart } from "./quant-plan.ts";

export const QUANT_KEY = "ai-daily:quant:v1";
export const QUANT_VERSION = 1;
export const MAX_VARIANTS = 3;
export const MAX_NOTE = 5000;

export interface Attempt {
  date: string;
  correct: boolean;
  seconds: number;
  mode: "practice" | "mock";
}
export interface MockResult {
  id: string;
  date: string;
  score: number;
  total: number;
  seconds: number;
  answers: { slug: string; correct: boolean }[];
}
export interface AlphaEntry {
  id: string;
  date: string; // ngày ghi (giờ VN)
  idea: string; // ý tưởng kinh tế, BẮT BUỘC; cùng ý tưởng (so khớp không phân biệt hoa thường) = cùng nhóm biến thể
  expression: string;
  settings: string;
  data_category: string;
  sharpe: number | null;
  fitness: number | null;
  turnover: number | null;
  drawdown: number | null;
  max_corr: number | null;
  passed: boolean;
  why: string; // qua hay trượt và vì sao
  next: string; // lần sau thử gì
}
export interface QuantState {
  version: number;
  problems: Record<string, Attempt[]>;
  cards: Record<string, Card>; // "qp:<slug>"
  mocks: MockResult[];
  journal: AlphaEntry[];
  checklist: Record<string, boolean>; // "<YYYY-MM>|<nội dung mục>" -> đã tick
  last_export: string | null; // ISO
  review: Record<string, string[]>; // tiêu chí duyệt đã tick cho từng bài nháp: "lesson:slug" -> [mã tiêu chí]
  alpha_notes: Record<string, string>; // ghi chú BRAIN riêng của bạn cho từng alpha trong thư viện (slug -> văn bản)
}

export const emptyQuantState = (): QuantState => ({
  version: QUANT_VERSION,
  problems: {},
  cards: {},
  mocks: [],
  journal: [],
  checklist: {},
  last_export: null,
  alpha_notes: {},
  review: {},
});

const num = (v: unknown): number | null => (typeof v === "number" && Number.isFinite(v) ? v : null);
const str = (v: unknown): string => (typeof v === "string" ? v : "");
const obj = (v: unknown) => (v && typeof v === "object" && !Array.isArray(v) ? (v as Record<string, any>) : {});

/** Chấp nhận dữ liệu thiếu trường hoặc rác: điền mặc định, bỏ phần không hợp lệ. */
export function normalizeQuant(raw: unknown): QuantState {
  const base = emptyQuantState();
  if (!raw || typeof raw !== "object") return base;
  const r = raw as Record<string, any>;
  const problems: Record<string, Attempt[]> = {};
  for (const [slug, list] of Object.entries(obj(r.problems))) {
    if (!Array.isArray(list)) continue;
    problems[slug] = list
      .filter((a) => a && typeof a.date === "string" && typeof a.correct === "boolean")
      .map((a) => ({
        date: a.date,
        correct: a.correct,
        seconds: Math.max(0, Number(a.seconds) || 0),
        mode: a.mode === "mock" ? "mock" : "practice",
      }));
  }
  const cards: Record<string, Card> = {};
  for (const [id, c] of Object.entries(obj(r.cards))) {
    if (c && typeof c.due === "string" && typeof c.ease === "number" && typeof c.interval === "number") {
      cards[id] = {
        ease: c.ease,
        interval: c.interval,
        due: c.due,
        reps: Number(c.reps) || 0,
        lapses: Number(c.lapses) || 0,
        state: ["new", "learning", "review", "mastered"].includes(c.state) ? c.state : "learning",
      };
    }
  }
  const mocks: MockResult[] = (Array.isArray(r.mocks) ? r.mocks : [])
    .filter((m: any) => m && typeof m.date === "string" && Number.isFinite(m.score) && Number.isFinite(m.total))
    .map((m: any) => ({
      id: str(m.id) || `${m.date}-${m.score}`,
      date: m.date,
      score: Number(m.score),
      total: Number(m.total),
      seconds: Math.max(0, Number(m.seconds) || 0),
      answers: (Array.isArray(m.answers) ? m.answers : [])
        .filter((a: any) => a && typeof a.slug === "string")
        .map((a: any) => ({ slug: a.slug, correct: !!a.correct })),
    }));
  const journal: AlphaEntry[] = (Array.isArray(r.journal) ? r.journal : [])
    .filter((e: any) => e && typeof e.date === "string" && str(e.idea).trim() !== "")
    .map((e: any) => ({
      id: str(e.id) || `${e.date}-${Math.abs(hash(str(e.idea) + str(e.expression)))}`,
      date: e.date,
      idea: str(e.idea).trim(),
      expression: str(e.expression),
      settings: str(e.settings),
      data_category: str(e.data_category).trim(),
      sharpe: num(e.sharpe),
      fitness: num(e.fitness),
      turnover: num(e.turnover),
      drawdown: num(e.drawdown),
      max_corr: num(e.max_corr),
      passed: !!e.passed,
      why: str(e.why),
      next: str(e.next),
    }));
  const checklist: Record<string, boolean> = {};
  for (const [k, v] of Object.entries(obj(r.checklist))) if (v === true) checklist[k] = true;
  const review: Record<string, string[]> = {};
  for (const [k, v] of Object.entries(obj(r.review))) if (Array.isArray(v)) review[k] = [...new Set(v.filter((x) => typeof x === "string"))].slice(0, 20) as string[];
  const alpha_notes: Record<string, string> = {};
  for (const [k, v] of Object.entries(obj(r.alpha_notes))) if (typeof v === "string" && v.trim() !== "") alpha_notes[k] = v.slice(0, MAX_NOTE);
  return {
    version: QUANT_VERSION,
    problems,
    cards,
    mocks,
    journal,
    checklist,
    last_export: typeof r.last_export === "string" ? r.last_export : null,
    alpha_notes,
    review,
  };
}

function hash(s: string): number {
  let h = 0;
  for (let i = 0; i < s.length; i++) h = (Math.imul(31, h) + s.charCodeAt(i)) | 0;
  return h;
}

export function loadQuant(storage: Pick<Storage, "getItem"> | null = safeStorage()): QuantState {
  try {
    const text = storage?.getItem(QUANT_KEY);
    return normalizeQuant(text ? JSON.parse(text) : null);
  } catch {
    return emptyQuantState();
  }
}

export function saveQuant(state: QuantState, storage: Pick<Storage, "setItem"> | null = safeStorage()): boolean {
  try {
    storage?.setItem(QUANT_KEY, JSON.stringify(state));
    return storage != null;
  } catch {
    return false;
  }
}

export function exportQuantJson(state: QuantState, now: Date = new Date()): string {
  return JSON.stringify({ app: "ai-daily-quant", exported_at: now.toISOString(), state }, null, 2);
}

/** Nhận file export hoặc state trần. Ném Error có thông điệp tiếng Việt nếu không đọc được. */
export function importQuantJson(text: string): QuantState {
  let parsed: any;
  try {
    parsed = JSON.parse(text);
  } catch {
    throw new Error("File không phải JSON hợp lệ.");
  }
  const candidate = parsed?.app === "ai-daily-quant" ? parsed.state : parsed;
  if (!candidate || typeof candidate !== "object" || typeof candidate.version !== "number") {
    throw new Error("File không phải bản xuất Quant của ứng dụng này.");
  }
  if (candidate.version > QUANT_VERSION) {
    throw new Error("File được tạo bởi phiên bản mới hơn; hãy cập nhật trang rồi thử lại.");
  }
  return normalizeQuant(candidate);
}

const csvCell = (v: unknown) => {
  const s = v == null ? "" : String(v);
  // Chống "CSV injection": ô bắt đầu bằng = + - @ bị Excel hiểu là công thức. Biểu thức alpha hay bắt đầu bằng "-".
  const safe = /^[=+\-@\t\r]/.test(s) && !/^-?\d+(\.\d+)?$/.test(s) ? `'${s}` : s;
  return /[",\n\r]/.test(safe) ? `"${safe.replaceAll('"', '""')}"` : safe;
};

export const CSV_COLUMNS = [
  "date", "idea", "expression", "settings", "data_category",
  "sharpe", "fitness", "turnover", "drawdown", "max_corr", "passed", "why", "next",
] as const;

export function journalCsv(entries: AlphaEntry[]): string {
  const rows = entries.map((e) => CSV_COLUMNS.map((c) => csvCell(c === "passed" ? (e.passed ? "pass" : "fail") : e[c])).join(","));
  return "﻿" + [CSV_COLUMNS.join(","), ...rows].join("\r\n") + "\r\n"; // BOM: Excel đọc đúng tiếng Việt
}

// ---- Bài xác suất và hàng ôn SM-2 (tách biệt với flashcard AI/Ops) ----

export const cardId = (slug: string) => `qp:${slug}`;

/** Ghi một lần làm bài. Sai: vào hàng ôn, đến hạn ngày mai (thẻ cũ thì tính là quên). Đúng: thẻ cũ được ôn thành công. */
export function recordAttempt(
  state: QuantState,
  slug: string,
  a: { correct: boolean; seconds: number; mode?: "practice" | "mock" },
  today: string,
): QuantState {
  const attempt: Attempt = { date: today, correct: a.correct, seconds: Math.max(0, Math.round(a.seconds)), mode: a.mode ?? "practice" };
  const id = cardId(slug);
  const cards = { ...state.cards };
  if (!a.correct) cards[id] = review(cards[id] ?? newCard(today), 1, today); // quên: ôn lại ngày mai
  else if (cards[id]) cards[id] = review(cards[id], 4, today);
  return { ...state, problems: { ...state.problems, [slug]: [...(state.problems[slug] ?? []), attempt] }, cards };
}

/** Số bài đã làm (ít nhất một lần thử). `known` giới hạn trong các bài còn tồn tại. */
export function doneCount(state: QuantState, known?: Iterable<string>): number {
  const set = known ? new Set(known) : null;
  return Object.entries(state.problems).filter(([slug, a]) => a.length > 0 && (!set || set.has(slug))).length;
}

export function dueProblems(state: QuantState, today: string): string[] {
  return Object.entries(state.cards)
    .filter(([id, c]) => id.startsWith("qp:") && c.due <= today)
    .sort(([, a], [, b]) => a.due.localeCompare(b.due))
    .map(([id]) => id.slice(3));
}

/** Bài từng làm sai (lần thử gần nhất sai, hoặc có thẻ đang trong hàng ôn). */
export function wrongProblems(state: QuantState): Set<string> {
  const out = new Set<string>();
  for (const [slug, list] of Object.entries(state.problems)) {
    if (list.length && !list[list.length - 1].correct) out.add(slug);
  }
  for (const id of Object.keys(state.cards)) if (id.startsWith("qp:") && state.cards[id].state !== "mastered") out.add(id.slice(3));
  return out;
}

// ---- Thi thử ----

export function recordMock(state: QuantState, result: MockResult, today: string): QuantState {
  let next: QuantState = { ...state, mocks: [...state.mocks, result] };
  for (const a of result.answers) {
    next = recordAttempt(next, a.slug, { correct: a.correct, seconds: result.seconds / Math.max(1, result.answers.length), mode: "mock" }, today);
  }
  return next;
}

/** Điểm thi thử theo tuần (tuần bắt đầu thứ Hai): trung bình tỉ lệ đúng, thứ tự thời gian. */
export function weeklyMockScores(mocks: MockResult[]): { week: string; avg: number; count: number }[] {
  const by = new Map<string, number[]>();
  for (const m of mocks) {
    if (m.total <= 0) continue;
    const w = weekStart(m.date);
    by.set(w, [...(by.get(w) ?? []), m.score / m.total]);
  }
  return [...by.entries()]
    .sort(([a], [b]) => a.localeCompare(b))
    .map(([week, xs]) => ({ week, avg: xs.reduce((s, x) => s + x, 0) / xs.length, count: xs.length }));
}

// ---- Nhật ký alpha ----

export const ideaKey = (idea: string) => idea.trim().replace(/\s+/g, " ").toLowerCase();

export function variantCount(entries: AlphaEntry[], idea: string): number {
  const k = ideaKey(idea);
  return entries.filter((e) => ideaKey(e.idea) === k).length;
}

export type VariantCheck = { ok: true; count: number } | { ok: false; count: number; message: string };

/** Quy tắc: tối đa 3 biến thể mỗi ý tưởng. `count` là số biến thể đã có; mục mới sẽ là biến thể count+1. */
export function checkVariants(entries: AlphaEntry[], idea: string): VariantCheck {
  const count = variantCount(entries, idea);
  if (count >= MAX_VARIANTS) {
    return {
      ok: false,
      count,
      message: `Ý tưởng này đã có ${count} biến thể. Biến thể thứ ${count + 1} dễ là overfit: hãy đổi sang ý tưởng kinh tế khác.`,
    };
  }
  return { ok: true, count };
}

export function addEntry(state: QuantState, e: Omit<AlphaEntry, "id">, id: string): QuantState {
  if (e.idea.trim() === "") throw new Error("Phải điền ý tưởng kinh tế trước khi ghi.");
  return { ...state, journal: [...state.journal, { ...e, idea: e.idea.trim(), id }] };
}

export function removeEntry(state: QuantState, id: string): QuantState {
  return { ...state, journal: state.journal.filter((e) => e.id !== id) };
}

export function journalStats(entries: AlphaEntry[]) {
  const weeks = new Map<string, { tried: number; passed: number }>();
  for (const e of entries) {
    const w = weekStart(e.date);
    const cur = weeks.get(w) ?? { tried: 0, passed: 0 };
    cur.tried += 1;
    if (e.passed) cur.passed += 1;
    weeks.set(w, cur);
  }
  const cats = new Set(entries.filter((e) => e.passed && e.data_category).map((e) => e.data_category.trim().toLowerCase()));
  return {
    total: entries.length,
    passed: entries.filter((e) => e.passed).length,
    ideas: new Set(entries.map((e) => ideaKey(e.idea))).size,
    dataCategoriesPassed: cats.size,
    weeks: [...weeks.entries()].sort(([a], [b]) => a.localeCompare(b)).map(([week, v]) => ({ week, ...v })),
  };
}

/** Chọn ngẫu nhiên một alpha đã qua để luyện trình bày; `rand` tiêm vào để test. */
export function pickPresentation(entries: AlphaEntry[], rand: () => number = Math.random): AlphaEntry | null {
  const passed = entries.filter((e) => e.passed);
  return passed.length ? passed[Math.min(passed.length - 1, Math.floor(rand() * passed.length))] : null;
}

// ---- Sao lưu ----

/** Số ngày từ lần xuất gần nhất; null nếu chưa từng xuất. */
export function daysSinceExport(state: QuantState, today: string): number | null {
  if (!state.last_export) return null;
  const d = state.last_export.slice(0, 10);
  return Math.max(0, Math.round((Date.parse(`${today}T00:00:00Z`) - Date.parse(`${d}T00:00:00Z`)) / 86_400_000));
}

/** Nhắc xuất khi có dữ liệu để mất và (Chủ nhật hoặc quá 7 ngày chưa xuất). */
export function exportReminder(state: QuantState, today: string, isSunday: boolean): string | null {
  const hasData = state.journal.length > 0 || state.mocks.length > 0 || Object.keys(state.problems).length > 0;
  if (!hasData) return null;
  const since = daysSinceExport(state, today);
  if (since === null) return "Bạn chưa từng xuất bản sao lưu. Trình duyệt có thể xóa dữ liệu: hãy xuất JSON.";
  if (since > 7) return `Đã ${since} ngày chưa xuất bản sao lưu. Hãy xuất JSON.`;
  if (isSunday && since > 0) return "Chủ nhật: xuất JSON sao lưu tuần này.";
  return null;
}

export const markExported = (state: QuantState, now: Date = new Date()): QuantState => ({ ...state, last_export: now.toISOString() });

export function tick(state: QuantState, month: string, text: string, on: boolean): QuantState {
  const key = `${month}|${text}`;
  const checklist = { ...state.checklist };
  if (on) checklist[key] = true;
  else delete checklist[key];
  return { ...state, checklist };
}
export const isTicked = (state: QuantState, month: string, text: string) => state.checklist[`${month}|${text}`] === true;

// ---- Ghi chú BRAIN cho từng alpha của thư viện (riêng tư, nằm trong file export) ----
export function setAlphaNote(state: QuantState, slug: string, text: string): QuantState {
  const alpha_notes = { ...state.alpha_notes };
  if (text.trim() === "") delete alpha_notes[slug];
  else alpha_notes[slug] = text.slice(0, MAX_NOTE);
  return { ...state, alpha_notes };
}

// ---- Duyệt nội dung nháp: tick tiêu chí (riêng tư; lệnh `make approve` mới là thứ đổi file) ----
export function toggleReview(state: QuantState, id: string, criterion: string, on: boolean): QuantState {
  const cur = new Set(state.review[id] ?? []);
  if (on) cur.add(criterion);
  else cur.delete(criterion);
  const review = { ...state.review };
  if (cur.size) review[id] = [...cur];
  else delete review[id];
  return { ...state, review };
}
