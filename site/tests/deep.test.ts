import assert from "node:assert/strict";
import { test } from "node:test";
import { RUBRIC, exportFilename, genericLadder, tutorPrompt, writeupTemplate } from "../src/lib/deepdive.ts";
import {
  addCustom, addJournal, deepStats, emptyDeepState, finishPack, journaledToday, mergeDeep, normalizeDeep, percent, setRubric, setRung,
  setStage, setWriteup, startPack,
} from "../src/lib/deep-state.ts";
import { snapshotOf, parseSnapshot } from "../src/lib/sync.ts";
import { emptyState } from "../src/lib/state.ts";
import { emptyQuantState } from "../src/lib/quant-state.ts";

const pack = { slug: "x", title: "Linear attention", domain: "ai" as const, outcome: "...", paper: { title: "Parallelizing ...", url: "https://arxiv.org/abs/2406.06484" }, ladder: genericLadder() };

test("prompt gia sư: có paper, có quy tắc chống bịa và hỏi ngược, đúng bậc", () => {
  const p = tutorPrompt(pack, pack.ladder[2]);
  assert.match(p, /arxiv\.org\/abs\/2406\.06484/);
  assert.match(p, /Đừng đưa đáp án ngay/);
  assert.match(p, /chỉ ra mục, công thức, bảng hoặc hình/);
  assert.match(p, /"không chắc"/);
  assert.match(p, /bậc 3 \(Thế nào\)/);
  assert.match(tutorPrompt({ ...pack, domain: "quant" }, pack.ladder[0]), /tài chính định lượng/);
});

test("thang chung có đúng 5 bậc theo thứ tự; khung bài có các mục và trích paper", () => {
  assert.deepEqual(genericLadder().map((r) => r.level), [1, 2, 3, 4, 5]);
  const w = writeupTemplate(pack);
  for (const h of ["## 1. Vấn đề", "## 3. Công thức", "## 5. Thí nghiệm nhỏ của tôi", "## 6. Giới hạn", "## Tài liệu"]) assert.ok(w.includes(h), h);
  assert.ok(w.includes(pack.paper.url));
  assert.equal(RUBRIC.length, 6);
});

test("tên file xuất an toàn, bỏ dấu tiếng Việt", () => {
  assert.equal(exportFilename("Đào sâu: Linear attention & delta rule!", "2026-12-04"), "2026-12-04-dao-sau-linear-attention-delta-rule.md");
  assert.equal(exportFilename("???", "2026-12-04"), "2026-12-04-bai-phan-tich.md");
});

test("tiến độ: bắt đầu, chặng, bậc, rubric, bài viết, xong gói", () => {
  const d = "2026-12-04";
  let s = startPack(emptyDeepState(), "x", d);
  assert.equal(s.active, "x");
  s = setStage(s, "x", 0, true, d);
  s = setStage(s, "x", 1, true, d);
  s = setStage(s, "x", 1, false, d);
  s = setRung(s, "x", 3, true, d);
  s = setRubric(s, "x", "code", true, d);
  s = setWriteup(s, "x", "a".repeat(250), d);
  assert.deepEqual(s.packs.x.stages, [0]);
  assert.deepEqual(s.packs.x.ladder, [3]);
  assert.equal(percent(s.packs.x), 20);
  s = finishPack(s, "x", d);
  assert.equal(s.packs.x.finished, d);
  assert.equal(s.active, null);
  const st = deepStats(s, d);
  assert.equal(st.finished, 1);
  assert.equal(st.writeups, 1);
});

test("nhật ký: bắt buộc ghi ít nhất một điều; đếm lần bắt được AI sai và chuỗi ngày", () => {
  let s = emptyDeepState();
  assert.throws(() => addJournal(s, { date: "2026-12-04", pack: "x", understood: " ", stuck: "", ai_wrong: "", minutes: 30 }, "j0"), /ít nhất một/);
  s = addJournal(s, { date: "2026-12-03", pack: "x", understood: "S là ma trận dk×dv", stuck: "", ai_wrong: "", minutes: 40 }, "j1");
  s = addJournal(s, { date: "2026-12-04", pack: "x", understood: "", stuck: "", ai_wrong: "Nói beta luôn bằng 1", minutes: 45 }, "j2");
  const st = deepStats(s, "2026-12-04");
  assert.equal(st.aiWrong, 1);
  assert.equal(st.minutes, 85);
  assert.equal(st.streak, 2);
  assert.equal(journaledToday(s, "2026-12-04"), true);
  assert.equal(deepStats(s, "2026-12-06").streak, 0);
});

test("dữ liệu rác bị lọc; gói tự tạo chỉ nhận link http(s)", () => {
  const s = normalizeDeep({ packs: { a: { started: "2026-12-01", stages: [0, 9, "x", 2], ladder: [0, 1, 5, 6] } }, custom: { b: { title: "t", url: "javascript:alert(1)" }, c: { title: "t", url: "https://arxiv.org/abs/1" } }, journal: [{ nope: 1 }] });
  assert.deepEqual(s.packs.a.stages, [0, 2]);
  assert.deepEqual(s.packs.a.ladder, [1, 5]);
  assert.deepEqual(Object.keys(s.custom), ["c"]);
  assert.equal(s.journal.length, 0);
  assert.deepEqual(addCustom(emptyDeepState(), { id: "c", title: "t", url: "https://x", summary: "", domain: "ai" }, "2026-12-04").custom.c.created, "2026-12-04");
});

test("gộp đồng bộ: hợp chặng, bậc, nhật ký; bài viết giữ bản dài hơn; idempotent", () => {
  const d = "2026-12-04";
  let a = setWriteup(setStage(startPack(emptyDeepState(), "x", d), "x", 0, true, d), "x", "ngắn", d);
  a = addJournal(a, { date: d, pack: "x", understood: "A", stuck: "", ai_wrong: "", minutes: 10 }, "ja");
  let b = setWriteup(setStage(startPack(emptyDeepState(), "x", "2026-12-01"), "x", 3, true, d), "x", "bản dài hơn nhiều", d);
  b = addJournal(b, { date: d, pack: "x", understood: "B", stuck: "", ai_wrong: "", minutes: 10 }, "jb");
  const m = mergeDeep(a, b);
  assert.deepEqual(m.packs.x.stages, [0, 3]);
  assert.equal(m.packs.x.started, "2026-12-01");
  assert.equal(m.packs.x.writeup, "bản dài hơn nhiều");
  assert.deepEqual(m.journal.map((e) => e.id).sort(), ["ja", "jb"]);
  assert.deepEqual(mergeDeep(m, m), m);
});

test("bản sao lưu đồng bộ mang theo trạng thái Đào sâu; bản cũ không có thì rỗng", () => {
  const deep = startPack(emptyDeepState(), "x", "2026-12-04");
  const snap = parseSnapshot(JSON.stringify(snapshotOf(emptyState(), emptyQuantState(), new Date(), deep)));
  assert.equal(snap.deep_state!.active, "x");
  const old = parseSnapshot(JSON.stringify({ app: "ai-daily-sync", version: 1, saved_at: "x", app_state: {}, quant_state: {} }));
  assert.deepEqual(old.deep_state, emptyDeepState());
});
