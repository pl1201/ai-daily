// Trạng thái "Đào sâu" trong localStorage (ADR-0009). Riêng tư; đi kèm đồng bộ Gist mã hóa (ADR-0008).
import { safeStorage } from "./state.ts";

export const DEEP_KEY = "ai-daily:deep:v1";
export const DEEP_VERSION = 1;
const MAX_TEXT = 20000;

export interface PackProgress {
  started: string;
  stages: number[]; // chỉ số chặng đã xong, 0-4
  ladder: number[]; // bậc câu hỏi đã đạt, 1-5
  rubric: string[];
  writeup: string;
  finished: string | null;
}
export interface CustomPack {
  id: string; // id của tin paper
  title: string;
  url: string;
  summary: string;
  domain: "ai" | "quant";
  created: string;
}
export interface DeepJournal {
  id: string;
  date: string;
  pack: string;
  understood: string;
  stuck: string;
  ai_wrong: string; // gia sư AI sai ở đâu (để trống nếu không)
  minutes: number;
}
export interface DeepState {
  version: number;
  active: string | null;
  packs: Record<string, PackProgress>;
  custom: Record<string, CustomPack>;
  journal: DeepJournal[];
}

export const emptyDeepState = (): DeepState => ({ version: DEEP_VERSION, active: null, packs: {}, custom: {}, journal: [] });

const obj = (v: unknown) => (v && typeof v === "object" && !Array.isArray(v) ? (v as Record<string, any>) : {});
const str = (v: unknown, max = MAX_TEXT) => (typeof v === "string" ? v.slice(0, max) : "");
const ints = (v: unknown, lo: number, hi: number) =>
  Array.isArray(v) ? [...new Set(v.filter((x) => Number.isInteger(x) && x >= lo && x <= hi) as number[])].sort((a, b) => a - b) : [];

export function normalizeDeep(raw: unknown): DeepState {
  const r = obj(raw);
  const packs: Record<string, PackProgress> = {};
  for (const [slug, p] of Object.entries(obj(r.packs))) {
    if (typeof p?.started !== "string") continue;
    packs[slug] = {
      started: p.started,
      stages: ints(p.stages, 0, 4),
      ladder: ints(p.ladder, 1, 5),
      rubric: Array.isArray(p.rubric) ? [...new Set(p.rubric.filter((x: unknown) => typeof x === "string"))] as string[] : [],
      writeup: str(p.writeup),
      finished: typeof p.finished === "string" ? p.finished : null,
    };
  }
  const custom: Record<string, CustomPack> = {};
  for (const [id, c] of Object.entries(obj(r.custom))) {
    if (typeof c?.title !== "string" || typeof c?.url !== "string" || !/^https?:\/\//.test(c.url)) continue;
    custom[id] = { id, title: str(c.title, 300), url: c.url, summary: str(c.summary, 2000), domain: c.domain === "quant" ? "quant" : "ai", created: str(c.created, 30) };
  }
  const journal: DeepJournal[] = (Array.isArray(r.journal) ? r.journal : [])
    .filter((e: any) => e && typeof e.date === "string" && typeof e.pack === "string")
    .map((e: any) => ({
      id: str(e.id, 60) || `${e.date}-${e.pack}`,
      date: e.date,
      pack: e.pack,
      understood: str(e.understood),
      stuck: str(e.stuck),
      ai_wrong: str(e.ai_wrong),
      minutes: Math.max(0, Math.min(600, Number(e.minutes) || 0)),
    }));
  return { version: DEEP_VERSION, active: typeof r.active === "string" ? r.active : null, packs, custom, journal };
}

export function loadDeep(storage: Pick<Storage, "getItem"> | null = safeStorage()): DeepState {
  try {
    const t = storage?.getItem(DEEP_KEY);
    return normalizeDeep(t ? JSON.parse(t) : null);
  } catch {
    return emptyDeepState();
  }
}

export function saveDeep(state: DeepState, storage: Pick<Storage, "setItem"> | null = safeStorage()): boolean {
  try {
    storage?.setItem(DEEP_KEY, JSON.stringify(state));
    return storage != null;
  } catch {
    return false;
  }
}

const progressOf = (s: DeepState, slug: string, today: string): PackProgress =>
  s.packs[slug] ?? { started: today, stages: [], ladder: [], rubric: [], writeup: "", finished: null };

export function startPack(s: DeepState, slug: string, today: string): DeepState {
  return { ...s, active: slug, packs: { ...s.packs, [slug]: progressOf(s, slug, today) } };
}

function toggleIn<T>(list: T[], x: T, on: boolean): T[] {
  const set = new Set(list);
  if (on) set.add(x);
  else set.delete(x);
  return [...set];
}

export function setStage(s: DeepState, slug: string, stage: number, on: boolean, today: string): DeepState {
  const p = progressOf(s, slug, today);
  return { ...s, packs: { ...s.packs, [slug]: { ...p, stages: toggleIn(p.stages, stage, on).sort((a, b) => a - b) } } };
}
export function setRung(s: DeepState, slug: string, level: number, on: boolean, today: string): DeepState {
  const p = progressOf(s, slug, today);
  return { ...s, packs: { ...s.packs, [slug]: { ...p, ladder: toggleIn(p.ladder, level, on).sort((a, b) => a - b) } } };
}
export function setRubric(s: DeepState, slug: string, id: string, on: boolean, today: string): DeepState {
  const p = progressOf(s, slug, today);
  return { ...s, packs: { ...s.packs, [slug]: { ...p, rubric: toggleIn(p.rubric, id, on) } } };
}
export function setWriteup(s: DeepState, slug: string, text: string, today: string): DeepState {
  const p = progressOf(s, slug, today);
  return { ...s, packs: { ...s.packs, [slug]: { ...p, writeup: text.slice(0, MAX_TEXT) } } };
}
export function finishPack(s: DeepState, slug: string, today: string): DeepState {
  const p = progressOf(s, slug, today);
  return { ...s, active: s.active === slug ? null : s.active, packs: { ...s.packs, [slug]: { ...p, finished: today } } };
}
export function addCustom(s: DeepState, c: Omit<CustomPack, "created">, today: string): DeepState {
  return { ...s, custom: { ...s.custom, [c.id]: s.custom[c.id] ?? { ...c, created: today } } };
}
export function addJournal(s: DeepState, e: Omit<DeepJournal, "id">, id: string): DeepState {
  if (!e.understood.trim() && !e.stuck.trim() && !e.ai_wrong.trim()) throw new Error("Ghi ít nhất một điều: hiểu được, còn vướng, hoặc gia sư AI sai ở đâu.");
  return { ...s, journal: [...s.journal, { ...e, id }] };
}

/** Phần trăm tiến độ một gói: 5 chặng, mỗi chặng 20%. */
export const percent = (p: PackProgress | undefined) => Math.round(((p?.stages.length ?? 0) / 5) * 100);

export function deepStats(s: DeepState, today: string) {
  const days = new Set(s.journal.map((e) => e.date));
  let streak = 0;
  for (let d = new Date(`${today}T00:00:00Z`); days.has(d.toISOString().slice(0, 10)); d.setUTCDate(d.getUTCDate() - 1)) streak++;
  return {
    finished: Object.values(s.packs).filter((p) => p.finished).length,
    writeups: Object.values(s.packs).filter((p) => p.writeup.trim().length >= 200).length,
    aiWrong: s.journal.filter((e) => e.ai_wrong.trim()).length,
    minutes: s.journal.reduce((n, e) => n + e.minutes, 0),
    streak,
  };
}

export const journaledToday = (s: DeepState, today: string) => s.journal.some((e) => e.date === today);

/** Gộp cho đồng bộ (ADR-0008): hợp, không mất gì; trùng thì giữ của máy này (`a`), riêng mảng thì hợp. */
export function mergeDeep(a: DeepState, b: DeepState): DeepState {
  const packs: Record<string, PackProgress> = { ...b.packs };
  for (const [slug, p] of Object.entries(a.packs)) {
    const o = packs[slug];
    packs[slug] = !o
      ? p
      : {
          started: [p.started, o.started].sort()[0],
          stages: [...new Set([...p.stages, ...o.stages])].sort((x, y) => x - y),
          ladder: [...new Set([...p.ladder, ...o.ladder])].sort((x, y) => x - y),
          rubric: [...new Set([...p.rubric, ...o.rubric])],
          writeup: p.writeup.length >= o.writeup.length ? p.writeup : o.writeup,
          finished: p.finished ?? o.finished,
        };
  }
  const journal = new Map<string, DeepJournal>();
  for (const e of [...b.journal, ...a.journal]) journal.set(e.id, e);
  return {
    version: DEEP_VERSION,
    active: a.active ?? b.active,
    packs,
    custom: { ...b.custom, ...a.custom },
    journal: [...journal.values()].sort((x, y) => x.date.localeCompare(y.date) || x.id.localeCompare(y.id)),
  };
}
