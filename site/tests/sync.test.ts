import assert from "node:assert/strict";
import { test } from "node:test";
import { decrypt, encrypt, DecryptError } from "../src/lib/sync-crypto.ts";
import {
  GIST_FILE, SECRET_KEY, SYNC_KEY, SyncError, forgetSecrets, githubGist, loadSyncConfig, mergeApp, mergeQuant, parseSnapshot,
  pickCard, saveSyncConfig, snapshotOf, syncNow, type GistApi,
} from "../src/lib/sync.ts";
import { emptyState, normalize, type AppState } from "../src/lib/state.ts";
import { addEntry, emptyQuantState, normalizeQuant, recordAttempt, setAlphaNote, toggleReview, type AlphaEntry, type QuantState } from "../src/lib/quant-state.ts";
import { newCard, review } from "../src/lib/sm2.ts";

const ITER = 1000; // nhanh cho test; giá trị thật là 310.000
const entry = (over: Partial<Omit<AlphaEntry, "id">> = {}): Omit<AlphaEntry, "id"> => ({
  date: "2026-12-02", idea: "Ý tưởng bí mật", expression: "-rank(close)", settings: "", data_category: "price", sharpe: 1, fitness: null,
  turnover: null, drawdown: null, max_corr: null, passed: true, why: "", next: "", ...over,
});

// ------------------------------------------------------------------ mã hóa
test("mã hóa rồi giải mã trả đúng nội dung; bản mã không chứa nội dung gốc", async () => {
  const secret = '{"journal":"alpha bí mật -rank(close)"}';
  const blob = await encrypt(secret, "cum-mat-khau-dai", ITER);
  assert.ok(!blob.includes("bí mật") && !blob.includes("rank"));
  assert.equal(await decrypt(blob, "cum-mat-khau-dai"), secret);
  assert.notEqual(blob, await encrypt(secret, "cum-mat-khau-dai", ITER), "mỗi lần dùng salt và iv ngẫu nhiên");
});

test("sai cụm mật khẩu, bản mã bị sửa hoặc nội dung lạ đều bị từ chối bằng thông báo tiếng Việt", async () => {
  const blob = await encrypt("dữ liệu", "cum-mat-khau-dai", ITER);
  await assert.rejects(decrypt(blob, "sai-mat-khau-roi"), (e: Error) => e instanceof DecryptError && /Sai cụm mật khẩu/.test(e.message));
  const tampered = JSON.parse(blob);
  tampered.ct = tampered.ct.slice(0, -4) + "AAAA";
  await assert.rejects(decrypt(JSON.stringify(tampered), "cum-mat-khau-dai"), DecryptError);
  await assert.rejects(decrypt("không phải json", "x"), /không phải bản sao lưu/);
  await assert.rejects(decrypt(JSON.stringify({ app: "ai-daily-sync", v: 1, iter: 9e9, ct: "x", salt: "", iv: "" }), "x"), /tham số/);
  await assert.rejects(encrypt("x", "ngan", ITER), /ít nhất 8 ký tự/);
});

// ------------------------------------------------------------------ gộp
function appWith(over: Partial<AppState>): AppState {
  return normalize({ ...emptyState(), ...over });
}

test("gộp thẻ: giữ thẻ đã ôn nhiều hơn, hòa thì lấy hạn muộn hơn", () => {
  const fresh = newCard("2026-12-01");
  const reviewed = review(review(fresh, 4, "2026-12-01"), 4, "2026-12-02");
  assert.equal(pickCard(fresh, reviewed), reviewed);
  assert.equal(pickCard(reviewed, fresh), reviewed);
  const later = { ...fresh, due: "2026-12-09" };
  assert.equal(pickCard(fresh, later), later);
});

test("gộp trạng thái AI/Ops: hợp các tập, không mất gì, cài đặt giữ của máy này, idempotent", () => {
  const a = appWith({
    read: { x: "2026-12-02" }, saved: { s1: { saved_at: "2026-12-01", snapshot: { title: "A", url: "https://a", source: "hn" } } },
    cards: { "quiz:l:0": newCard("2026-12-01") }, quiz_log: { l: { date: "2026-12-01", correct: 1, total: 3 } },
    streak: { current: 2, best: 5, last_day: "2026-12-01" }, settings: { priority_tracks: ["mlops"], theme: "dark" },
  });
  const b = appWith({
    read: { y: "2026-12-02", x: "2026-12-01" }, saved: { s2: { saved_at: "2026-12-02", snapshot: { title: "B", url: "https://b", source: "hn" } } },
    cards: { "term:t": newCard("2026-12-02") }, quiz_log: { l: { date: "2026-12-02", correct: 3, total: 3 } },
    streak: { current: 4, best: 4, last_day: "2026-12-02" }, settings: { priority_tracks: [], theme: "light" },
  });
  const m = mergeApp(a, b);
  assert.deepEqual(Object.keys(m.read).sort(), ["x", "y"]);
  assert.equal(m.read.x, "2026-12-01", "ngày đọc sớm hơn được giữ");
  assert.deepEqual(Object.keys(m.saved).sort(), ["s1", "s2"]);
  assert.deepEqual(Object.keys(m.cards).sort(), ["quiz:l:0", "term:t"]);
  assert.equal(m.quiz_log.l.correct, 3, "kết quả quiz mới hơn thắng");
  assert.deepEqual(m.streak, { current: 4, best: 5, last_day: "2026-12-02" });
  assert.deepEqual(m.settings, a.settings);
  assert.deepEqual(mergeApp(m, m), m);
  assert.deepEqual(mergeApp(m, a), m, "gộp lại bản cũ không đổi gì");
});

test("gộp Quant: nhật ký, lượt làm bài, thi thử, checklist, ghi chú, tiêu chí duyệt đều là hợp; không trùng lặp", () => {
  let a = addEntry(emptyQuantState(), entry({ idea: "Chỉ có ở máy A" }), "a1");
  a = recordAttempt(a, "p1", { correct: false, seconds: 30 }, "2026-12-02");
  a = setAlphaNote(a, "dao-chieu-5-ngay", "ghi chú máy A");
  a = toggleReview(a, "lesson:x", "read", true);
  let b = addEntry(emptyQuantState(), entry({ idea: "Chỉ có ở máy B" }), "b1");
  b = recordAttempt(b, "p1", { correct: false, seconds: 30 }, "2026-12-02"); // cùng lượt: không được đếm hai lần
  b = recordAttempt(b, "p2", { correct: true, seconds: 10 }, "2026-12-03");
  b = setAlphaNote(b, "dao-chieu-5-ngay", "ghi chú máy B");
  b = setAlphaNote(b, "dong-luong-12-1", "chỉ có ở B");
  b = toggleReview(b, "lesson:x", "sources", true);
  b = { ...b, checklist: { "2026-12|A": true }, last_export: "2026-12-03T00:00:00.000Z" };
  const m = mergeQuant(a, b);
  assert.deepEqual(m.journal.map((e) => e.id).sort(), ["a1", "b1"]);
  assert.equal(m.problems.p1.length, 1, "lượt làm bài trùng không nhân đôi");
  assert.equal(m.problems.p2.length, 1);
  assert.equal(m.alpha_notes["dao-chieu-5-ngay"], "ghi chú máy A", "trùng khóa: giữ ghi chú trên máy này");
  assert.equal(m.alpha_notes["dong-luong-12-1"], "chỉ có ở B");
  assert.deepEqual(m.review["lesson:x"].sort(), ["read", "sources"]);
  assert.deepEqual(m.checklist, { "2026-12|A": true });
  assert.equal(m.last_export, "2026-12-03T00:00:00.000Z");
  assert.deepEqual(mergeQuant(m, m), m);
  assert.deepEqual(mergeQuant(m, b).journal.map((e) => e.id).sort(), ["a1", "b1"], "idempotent theo nội dung");
});

test("gộp với trạng thái rỗng không đổi gì (máy mới)", () => {
  const a = addEntry(emptyQuantState(), entry(), "a1");
  assert.deepEqual(mergeQuant(a, emptyQuantState()), a);
  assert.deepEqual(mergeQuant(emptyQuantState(), a).journal, a.journal);
  assert.deepEqual(mergeApp(emptyState(), emptyState()), emptyState());
});

// ------------------------------------------------------------------ Gist giả trong bộ nhớ
function memoryGist() {
  const files = new Map<string, string>();
  let n = 0;
  const calls: string[] = [];
  const api: GistApi = {
    async create(content) {
      calls.push("create");
      const id = `g${++n}`;
      files.set(id, content);
      return id;
    },
    async update(id, content) {
      calls.push("update");
      if (!files.has(id)) throw new SyncError("not_found", "x");
      files.set(id, content);
    },
    async get(id) {
      calls.push("get");
      const c = files.get(id);
      if (c === undefined) throw new SyncError("not_found", "x");
      return c;
    },
  };
  return { api, files, calls };
}

test("hai thiết bị đồng bộ qua Gist: không mất dữ liệu của bên nào, Gist chỉ chứa bản mã hóa", async () => {
  const gist = memoryGist();
  const pass = "cum-mat-khau-dai";
  const deviceA = { app: emptyState(), quant: addEntry(emptyQuantState(), entry({ idea: "Alpha máy A" }), "a1") };
  const first = await syncNow({ api: gist.api, gistId: null, passphrase: pass, local: deviceA, iterations: ITER });
  assert.equal(first.created, true);
  assert.deepEqual(gist.calls, ["create"]);
  const stored = gist.files.get(first.gistId)!;
  assert.ok(!stored.includes("Alpha máy A") && !stored.includes("rank"), "nhật ký alpha không bao giờ ở dạng rõ trên Gist");

  const deviceB = { app: emptyState(), quant: recordAttempt(addEntry(emptyQuantState(), entry({ idea: "Alpha máy B" }), "b1"), "p1", { correct: true, seconds: 5 }, "2026-12-02") };
  const second = await syncNow({ api: gist.api, gistId: first.gistId, passphrase: pass, local: deviceB, iterations: ITER });
  assert.equal(second.created, false);
  assert.deepEqual(second.quant.journal.map((e) => e.id).sort(), ["a1", "b1"]);
  assert.equal(second.added?.journal, 1, "B nhận thêm 1 mục nhật ký từ A");

  const third = await syncNow({ api: gist.api, gistId: first.gistId, passphrase: pass, local: deviceA, iterations: ITER });
  assert.deepEqual(third.quant.journal.map((e) => e.id).sort(), ["a1", "b1"], "A nhận mục của B");
  assert.equal(third.quant.problems.p1.length, 1);
  const snap = parseSnapshot(await decrypt(gist.files.get(first.gistId)!, pass));
  assert.equal(snap.quant_state.journal.length, 2);
});

test("sai cụm mật khẩu: dừng, không ghi đè Gist, dữ liệu máy này nguyên vẹn", async () => {
  const gist = memoryGist();
  const first = await syncNow({ api: gist.api, gistId: null, passphrase: "cum-mat-khau-dai", local: { app: emptyState(), quant: emptyQuantState() }, iterations: ITER });
  const before = gist.files.get(first.gistId)!;
  await assert.rejects(
    syncNow({ api: gist.api, gistId: first.gistId, passphrase: "mat-khau-sai-roi", local: { app: emptyState(), quant: emptyQuantState() }, iterations: ITER }),
    (e: Error) => e instanceof SyncError && e.code === "format" && /Sai cụm mật khẩu/.test(e.message),
  );
  assert.equal(gist.files.get(first.gistId), before);
  assert.deepEqual(gist.calls.filter((c) => c === "update"), []);
});

test("parseSnapshot từ chối nội dung lạ và chuẩn hóa dữ liệu rác", () => {
  assert.throws(() => parseSnapshot("xxx"), /không đọc được/);
  assert.throws(() => parseSnapshot(JSON.stringify({ app: "ai-daily", version: 1 })), /không đúng định dạng/);
  const s = parseSnapshot(JSON.stringify({ app: "ai-daily-sync", version: 1, saved_at: "x", app_state: { cards: "rác" }, quant_state: { journal: [{ nope: 1 }] } }));
  assert.deepEqual(s.quant_state, normalizeQuant({}));
});

// ------------------------------------------------------------------ REST client với fetch giả
function fakeFetch(handler: (url: string, init: RequestInit) => { status: number; body?: unknown }, log: { url: string; init: RequestInit }[] = []): typeof fetch {
  return (async (url: string, init: RequestInit) => {
    log.push({ url, init });
    const r = handler(url, init);
    return new Response(JSON.stringify(r.body ?? {}), { status: r.status, headers: { "content-type": "application/json" } });
  }) as unknown as typeof fetch;
}

test("tạo Gist: bí mật (public=false), đúng tên file, có Authorization và phiên bản API", async () => {
  const log: { url: string; init: RequestInit }[] = [];
  const api = githubGist("tok123", fakeFetch(() => ({ status: 201, body: { id: "abc" } }), log));
  assert.equal(await api.create("NOIDUNG"), "abc");
  const { url, init } = log[0];
  assert.equal(url, "https://api.github.com/gists");
  assert.equal(init.method, "POST");
  const body = JSON.parse(String(init.body));
  assert.equal(body.public, false);
  assert.equal(body.files[GIST_FILE].content, "NOIDUNG");
  const h = init.headers as Record<string, string>;
  assert.equal(h.Authorization, "Bearer tok123");
  assert.match(h["X-GitHub-Api-Version"], /^\d{4}-\d{2}-\d{2}$/);
});

test("cập nhật và tải Gist; lỗi HTTP được dịch ra thông báo tiếng Việt kèm mã", async () => {
  const log: { url: string; init: RequestInit }[] = [];
  const ok = githubGist("t", fakeFetch((u) => (u.endsWith("/gists/id1") ? { status: 200, body: { files: { [GIST_FILE]: { content: "X", truncated: false } } } } : { status: 404 }), log));
  assert.equal(await ok.get("id1"), "X");
  await ok.update("id1", "Y");
  assert.equal(log[1].init.method, "PATCH");
  assert.equal(JSON.parse(String(log[1].init.body)).files[GIST_FILE].content, "Y");
  const expectations: [number, string, RegExp][] = [[401, "auth", /Token sai/], [403, "forbidden", /thiếu quyền Gists/], [404, "not_found", /Không thấy Gist/], [500, "http", /500/]];
  for (const [status, code, re] of expectations) {
    await assert.rejects(githubGist("t", fakeFetch(() => ({ status }))).get("id"), (e: SyncError) => e.code === code && re.test(e.message), String(status));
  }
  await assert.rejects(githubGist("t", (async () => { throw new TypeError("fail"); }) as unknown as typeof fetch).get("id"), (e: SyncError) => e.code === "network");
  await assert.rejects(githubGist("t", fakeFetch(() => ({ status: 200, body: { files: {} } }))).get("id"), (e: SyncError) => e.code === "format");
  await assert.rejects(githubGist("t", fakeFetch(() => ({ status: 200, body: { files: { [GIST_FILE]: { truncated: true, content: "" } } } }))).get("id"), (e: SyncError) => e.code === "too_large");
});

// ------------------------------------------------------------------ lưu cấu hình
function store() {
  const m = new Map<string, string>();
  return { getItem: (k: string) => m.get(k) ?? null, setItem: (k: string, v: string) => void m.set(k, v), removeItem: (k: string) => void m.delete(k), m };
}

test("token và cụm mật khẩu mặc định chỉ ở sessionStorage; ghi nhớ thì mới vào localStorage; không bao giờ trong file export", () => {
  const local = store();
  const session = store();
  saveSyncConfig({ gist_id: "g1", token: "T", passphrase: "P-long-enough", remember: false }, local, session);
  assert.ok(!local.m.has(SECRET_KEY) && session.m.has(SECRET_KEY));
  assert.deepEqual(JSON.parse(local.m.get(SYNC_KEY)!), { gist_id: "g1" });
  assert.deepEqual(loadSyncConfig(local, session), { gist_id: "g1", token: "T", passphrase: "P-long-enough", remember: false });
  saveSyncConfig({ gist_id: "g1", token: "T", passphrase: "P-long-enough", remember: true }, local, session);
  assert.ok(local.m.has(SECRET_KEY) && !session.m.has(SECRET_KEY));
  assert.equal(loadSyncConfig(local, store()).remember, true);
  forgetSecrets(local, session);
  assert.deepEqual(loadSyncConfig(local, session), { gist_id: "g1", token: "", passphrase: "", remember: false });
  const exported = JSON.stringify(snapshotOf(emptyState(), emptyQuantState()));
  assert.ok(!exported.includes("token") && !exported.includes("passphrase"));
});
