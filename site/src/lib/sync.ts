// Đồng bộ giữa các thiết bị qua một Gist của chính bạn (ADR-0008, flows 4.10).
// Gộp theo HỢP: không mất dữ liệu ở cả hai phía. Giới hạn đã ghi: xóa không lan truyền.
import { decrypt, encrypt, DecryptError } from "./sync-crypto.ts";
import { normalize, type AppState } from "./state.ts";
import { normalizeQuant, type AlphaEntry, type Attempt, type MockResult, type QuantState } from "./quant-state.ts";
import type { Card } from "./sm2.ts";
import { emptyDeepState, mergeDeep, normalizeDeep, type DeepState } from "./deep-state.ts";

export const GIST_FILE = "ai-daily-backup.json";
export const API_VERSION = "2026-03-10"; // phiên bản REST API GitHub được tài liệu gợi ý (docs.github.com/rest/gists)

export interface Snapshot {
  app: "ai-daily-sync";
  version: 1;
  saved_at: string;
  app_state: AppState;
  quant_state: QuantState;
  deep_state?: DeepState; // mục Đào sâu (ADR-0009); bản sao lưu cũ không có
}

// ---------------------------------------------------------------- gộp

/** Thẻ ôn tập: giữ thẻ đã được ôn nhiều hơn (reps + lapses); hòa thì lấy thẻ có hạn muộn hơn; vẫn hòa thì giữ `a`. */
export function pickCard(a: Card, b: Card): Card {
  const wa = a.reps + a.lapses;
  const wb = b.reps + b.lapses;
  if (wa !== wb) return wa > wb ? a : b;
  return b.due > a.due ? b : a;
}

function mergeCards(a: Record<string, Card>, b: Record<string, Card>): Record<string, Card> {
  const out = { ...a };
  for (const [id, card] of Object.entries(b)) out[id] = id in out ? pickCard(out[id], card) : card;
  return out;
}

/** `a` là bản trên máy này, `b` là bản từ Gist. Cài đặt (giao diện, track ưu tiên) luôn lấy của `a`. */
export function mergeApp(a: AppState, b: AppState): AppState {
  const read = { ...b.read };
  for (const [id, d] of Object.entries(a.read)) read[id] = id in read && read[id] < d ? read[id] : d;
  const saved = { ...b.saved };
  for (const [id, s] of Object.entries(a.saved)) saved[id] = id in saved && saved[id].saved_at > s.saved_at ? saved[id] : s;
  const quiz_log = { ...b.quiz_log };
  for (const [slug, e] of Object.entries(a.quiz_log)) {
    const o = quiz_log[slug];
    quiz_log[slug] = !o || e.date > o.date || (e.date === o.date && e.total >= o.total) ? e : o;
  }
  const sa = a.streak;
  const sb = b.streak;
  const newer = (sa.last_day ?? "") >= (sb.last_day ?? "") ? sa : sb;
  return {
    version: a.version,
    read,
    saved,
    cards: mergeCards(a.cards, b.cards),
    quiz_log,
    streak: { current: newer.current, best: Math.max(sa.best, sb.best), last_day: newer.last_day },
    settings: a.settings,
  };
}

const attemptKey = (slug: string, x: Attempt) => `${slug}|${x.date}|${x.correct}|${x.seconds}|${x.mode}`;

export function mergeQuant(a: QuantState, b: QuantState): QuantState {
  const problems: Record<string, Attempt[]> = {};
  for (const src of [a.problems, b.problems]) {
    for (const [slug, list] of Object.entries(src)) {
      const seen = new Set((problems[slug] ?? []).map((x) => attemptKey(slug, x)));
      problems[slug] = [...(problems[slug] ?? []), ...list.filter((x) => !seen.has(attemptKey(slug, x)) && seen.add(attemptKey(slug, x)))];
    }
  }
  for (const list of Object.values(problems)) list.sort((x, y) => x.date.localeCompare(y.date));
  const byId = <T extends { id: string; date: string }>(xs: T[], ys: T[]): T[] => {
    const m = new Map<string, T>();
    for (const x of [...ys, ...xs]) m.set(x.id, x);
    return [...m.values()].sort((p, q) => p.date.localeCompare(q.date) || p.id.localeCompare(q.id));
  };
  const alpha_notes = { ...b.alpha_notes, ...a.alpha_notes }; // trùng khóa: giữ ghi chú trên máy này
  const review: Record<string, string[]> = {};
  for (const src of [a.review, b.review]) for (const [id, xs] of Object.entries(src)) review[id] = [...new Set([...(review[id] ?? []), ...xs])];
  return {
    version: a.version,
    problems,
    cards: mergeCards(a.cards, b.cards),
    mocks: byId<MockResult>(a.mocks, b.mocks),
    journal: byId<AlphaEntry>(a.journal, b.journal),
    checklist: { ...b.checklist, ...a.checklist },
    last_export: [a.last_export, b.last_export].filter((x): x is string => !!x).sort().at(-1) ?? null,
    alpha_notes,
    review,
  };
}

export function snapshotOf(app: AppState, quant: QuantState, now: Date = new Date(), deep: DeepState = emptyDeepState()): Snapshot {
  return { app: "ai-daily-sync", version: 1, saved_at: now.toISOString(), app_state: app, quant_state: quant, deep_state: deep };
}

export function parseSnapshot(text: string): Snapshot {
  let raw: any;
  try {
    raw = JSON.parse(text);
  } catch {
    throw new SyncError("format", "Bản sao lưu không đọc được.");
  }
  if (raw?.app !== "ai-daily-sync" || raw.version !== 1) throw new SyncError("format", "Bản sao lưu không đúng định dạng hoặc từ phiên bản mới hơn.");
  return { ...raw, app_state: normalize(raw.app_state), quant_state: normalizeQuant(raw.quant_state), deep_state: normalizeDeep(raw.deep_state) };
}

/** Đếm những gì bản từ Gist đem lại cho máy này, để báo cho người dùng. */
export function countNew(local: { app: AppState; quant: QuantState }, remote: { app: AppState; quant: QuantState }) {
  const attempts = (q: QuantState) => Object.entries(q.problems).reduce((n, [slug, l]) => n + l.map((x) => attemptKey(slug, x)).length, 0);
  const merged = mergeQuant(local.quant, remote.quant);
  return {
    journal: merged.journal.length - local.quant.journal.length,
    attempts: attempts(merged) - attempts(local.quant),
    mocks: merged.mocks.length - local.quant.mocks.length,
    cards: Object.keys(mergeCards({ ...local.app.cards, ...local.quant.cards }, { ...remote.app.cards, ...remote.quant.cards })).length - Object.keys({ ...local.app.cards, ...local.quant.cards }).length,
    saved: Object.keys(mergeApp(local.app, remote.app).saved).length - Object.keys(local.app.saved).length,
  };
}

// ---------------------------------------------------------------- Gist

export type SyncCode = "auth" | "forbidden" | "not_found" | "network" | "format" | "too_large" | "http";

export class SyncError extends Error {
  code: SyncCode;
  constructor(code: SyncCode, message: string) {
    super(message);
    this.code = code;
  }
}

export interface GistApi {
  create(content: string): Promise<string>; // trả về id
  update(id: string, content: string): Promise<void>;
  get(id: string): Promise<string>;
}

export function githubGist(token: string, fetchImpl: typeof fetch = fetch): GistApi {
  const headers = {
    Authorization: `Bearer ${token}`,
    Accept: "application/vnd.github+json",
    "Content-Type": "application/json",
    "X-GitHub-Api-Version": API_VERSION,
  };
  async function call(method: string, path: string, body?: unknown): Promise<any> {
    let res: Response;
    try {
      res = await fetchImpl(`https://api.github.com${path}`, { method, headers, body: body ? JSON.stringify(body) : undefined });
    } catch {
      throw new SyncError("network", "Không kết nối được tới GitHub. Kiểm tra mạng rồi thử lại.");
    }
    if (res.ok) return res.json();
    if (res.status === 401) throw new SyncError("auth", "Token sai hoặc đã hết hạn.");
    if (res.status === 403) throw new SyncError("forbidden", "GitHub từ chối (thiếu quyền Gists hoặc vượt giới hạn tần suất). Thử lại sau, hoặc dùng token có quyền Gists.");
    if (res.status === 404) throw new SyncError("not_found", "Không thấy Gist: sai ID, hoặc token không có quyền với Gist này.");
    throw new SyncError("http", `GitHub trả lỗi ${res.status}.`);
  }
  return {
    async create(content) {
      const out = await call("POST", "/gists", { description: "Học mỗi ngày: bản sao lưu mã hóa", public: false, files: { [GIST_FILE]: { content } } });
      return String(out.id);
    },
    async update(id, content) {
      await call("PATCH", `/gists/${encodeURIComponent(id)}`, { files: { [GIST_FILE]: { content } } });
    },
    async get(id) {
      const out = await call("GET", `/gists/${encodeURIComponent(id)}`);
      const file = out.files?.[GIST_FILE];
      if (!file) throw new SyncError("format", `Gist này không có file ${GIST_FILE}.`);
      if (file.truncated) throw new SyncError("too_large", "Bản sao lưu quá lớn để tải qua API (hơn 1 MB).");
      return String(file.content);
    },
  };
}

export interface SyncResult {
  gistId: string;
  app: AppState;
  quant: QuantState;
  deep: DeepState;
  created: boolean;
  added: ReturnType<typeof countNew> | null;
}

/** Một lần đồng bộ: tải (nếu có) → giải mã → gộp → tải lên bản đã gộp. Không ghi vào localStorage: người gọi tự lưu `app`, `quant`. */
export async function syncNow(opts: {
  api: GistApi;
  gistId: string | null;
  passphrase: string;
  local: { app: AppState; quant: QuantState; deep?: DeepState };
  now?: Date;
  iterations?: number;
}): Promise<SyncResult> {
  const { api, passphrase, local } = opts;
  let app = local.app;
  let quant = local.quant;
  let deep = local.deep ?? emptyDeepState();
  let added: SyncResult["added"] = null;
  if (opts.gistId) {
    const remoteText = await api.get(opts.gistId);
    let plain: string;
    try {
      plain = await decrypt(remoteText, passphrase);
    } catch (e) {
      if (e instanceof DecryptError) throw new SyncError("format", e.message);
      throw e;
    }
    const remote = parseSnapshot(plain);
    added = countNew(local, { app: remote.app_state, quant: remote.quant_state });
    app = mergeApp(local.app, remote.app_state);
    quant = mergeQuant(local.quant, remote.quant_state);
    deep = mergeDeep(deep, remote.deep_state ?? emptyDeepState());
  }
  const content = await encrypt(JSON.stringify(snapshotOf(app, quant, opts.now, deep)), passphrase, opts.iterations);
  let gistId = opts.gistId;
  const created = !gistId;
  if (gistId) await api.update(gistId, content);
  else gistId = await api.create(content);
  return { gistId, app, quant, deep, created, added };
}

// ---------------------------------------------------------------- lưu cấu hình (không bao giờ đi vào file export)

export const SYNC_KEY = "ai-daily:sync:v1";
export const SECRET_KEY = "ai-daily:sync:secret";

export interface SyncConfig {
  gist_id: string | null;
  token: string;
  passphrase: string;
  remember: boolean;
}
type Store = Pick<Storage, "getItem" | "setItem" | "removeItem">;

/** gist_id luôn ở localStorage; token và cụm mật khẩu ở sessionStorage trừ khi người dùng chọn "ghi nhớ". */
export function loadSyncConfig(local: Store, session: Store): SyncConfig {
  const read = (s: Store, k: string) => {
    try {
      return JSON.parse(s.getItem(k) || "null");
    } catch {
      return null;
    }
  };
  const meta = read(local, SYNC_KEY) ?? {};
  const remembered = read(local, SECRET_KEY);
  const secret = remembered ?? read(session, SECRET_KEY) ?? {};
  return {
    gist_id: typeof meta.gist_id === "string" ? meta.gist_id : null,
    token: typeof secret.token === "string" ? secret.token : "",
    passphrase: typeof secret.passphrase === "string" ? secret.passphrase : "",
    remember: remembered != null,
  };
}

export function saveSyncConfig(cfg: SyncConfig, local: Store, session: Store): void {
  try {
    local.setItem(SYNC_KEY, JSON.stringify({ gist_id: cfg.gist_id }));
    const secret = JSON.stringify({ token: cfg.token, passphrase: cfg.passphrase });
    if (cfg.remember) {
      local.setItem(SECRET_KEY, secret);
      session.removeItem(SECRET_KEY);
    } else {
      session.setItem(SECRET_KEY, secret);
      local.removeItem(SECRET_KEY);
    }
  } catch {
    /* bị chặn lưu trữ: vẫn đồng bộ được trong phiên này */
  }
}

export function forgetSecrets(local: Store, session: Store): void {
  try {
    local.removeItem(SECRET_KEY);
    session.removeItem(SECRET_KEY);
  } catch {
    /* bỏ qua */
  }
}
