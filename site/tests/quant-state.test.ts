import assert from "node:assert/strict";
import { test } from "node:test";
import {
  setAlphaNote,
  addEntry, checkVariants, doneCount, dueProblems, emptyQuantState, exportQuantJson, exportReminder, importQuantJson,
  isTicked, journalCsv, journalStats, loadQuant, normalizeQuant, pickPresentation, QUANT_KEY, recordAttempt, recordMock,
  saveQuant, tick, variantCount, weeklyMockScores, wrongProblems, type AlphaEntry,
} from "../src/lib/quant-state.ts";
import { emptyState, STORAGE_KEY } from "../src/lib/state.ts";

const entry = (over: Partial<Omit<AlphaEntry, "id">> = {}): Omit<AlphaEntry, "id"> => ({
  date: "2026-12-02", idea: "Đảo chiều ngắn hạn", expression: "-rank(delta(close, 5))", settings: "USA TOP3000",
  data_category: "price", sharpe: 1.2, fitness: 0.9, turnover: 0.3, drawdown: 0.05, max_corr: 0.4, passed: false,
  why: "Sharpe thấp", next: "thử decay", ...over,
});

test("khóa lưu trữ riêng, không đụng khóa AI/Ops", () => {
  assert.notEqual(QUANT_KEY, STORAGE_KEY);
  const mem = new Map<string, string>();
  const storage = { getItem: (k: string) => mem.get(k) ?? null, setItem: (k: string, v: string) => void mem.set(k, v) };
  saveQuant(addEntry(emptyQuantState(), entry(), "a1"), storage);
  assert.deepEqual([...mem.keys()], [QUANT_KEY]);
  assert.equal(loadQuant(storage).journal.length, 1);
});

test("dữ liệu rác không làm hỏng: điền mặc định", () => {
  assert.deepEqual(normalizeQuant(null), emptyQuantState());
  assert.deepEqual(normalizeQuant("x"), emptyQuantState());
  const s = normalizeQuant({ problems: { a: "bad", b: [{ date: "2026-12-01", correct: true, seconds: -5 }, { nope: 1 }] }, journal: [{ date: "2026-12-01", idea: " " }], mocks: [{}] });
  assert.deepEqual(s.problems.a, undefined);
  assert.deepEqual(s.problems.b, [{ date: "2026-12-01", correct: true, seconds: 0, mode: "practice" }]);
  assert.equal(s.journal.length, 0, "ý tưởng rỗng bị bỏ");
  assert.equal(s.mocks.length, 0);
});

test("SM-2 quant tách biệt với flashcard AI/Ops", () => {
  const ai = emptyState();
  let q = recordAttempt(emptyQuantState(), "bayes-1", { correct: false, seconds: 400 }, "2026-12-02");
  assert.equal(Object.keys(ai.cards).length, 0);
  assert.ok(q.cards["qp:bayes-1"]);
  assert.deepEqual(dueProblems(q, "2026-12-02"), [], "sai hôm nay thì ôn lại ngày mai");
  assert.deepEqual(dueProblems(q, "2026-12-03"), ["bayes-1"]);
  q = recordAttempt(q, "bayes-1", { correct: true, seconds: 100 }, "2026-12-03"); // ôn thành công
  assert.equal(q.cards["qp:bayes-1"].reps >= 1, true);
  assert.deepEqual(dueProblems(q, "2026-12-03"), [], "đã dời hạn");
  q = recordAttempt(q, "other", { correct: true, seconds: 50 }, "2026-12-02");
  assert.equal(q.cards["qp:other"], undefined, "làm đúng ngay từ đầu thì không vào hàng ôn");
  assert.equal(doneCount(q), 2);
  assert.equal(doneCount(q, ["other"]), 1);
});

test("bài từng sai được nhận diện", () => {
  let q = recordAttempt(emptyQuantState(), "a", { correct: false, seconds: 1 }, "2026-12-02");
  q = recordAttempt(q, "b", { correct: true, seconds: 1 }, "2026-12-02");
  assert.deepEqual([...wrongProblems(q)], ["a"]);
});

test("quy tắc 3 biến thể: biến thể thứ 4 bị cảnh báo, không phân biệt hoa thường/khoảng trắng", () => {
  let s = emptyQuantState();
  for (let i = 0; i < 3; i++) {
    assert.equal(checkVariants(s.journal, "Đảo chiều ngắn hạn").ok, true, `biến thể ${i + 1}`);
    s = addEntry(s, entry({ idea: i === 1 ? "  đảo  chiều ngắn hạn " : "Đảo chiều ngắn hạn" }), `id${i}`);
  }
  assert.equal(variantCount(s.journal, "ĐẢO CHIỀU NGẮN HẠN"), 3);
  const c = checkVariants(s.journal, "đảo chiều ngắn hạn");
  assert.equal(c.ok, false);
  if (!c.ok) assert.match(c.message, /biến thể thứ 4/i);
  assert.equal(checkVariants(s.journal, "Momentum theo ngành").ok, true);
});

test("ý tưởng bắt buộc điền trước", () => {
  assert.throws(() => addEntry(emptyQuantState(), entry({ idea: "   " }), "x"), /ý tưởng/i);
});

test("thống kê nhật ký: theo tuần, số nhóm dữ liệu đã qua", () => {
  let s = emptyQuantState();
  s = addEntry(s, entry({ date: "2026-11-30", passed: true, data_category: "Price" }), "1");
  s = addEntry(s, entry({ date: "2026-12-02", passed: true, data_category: "price", idea: "i2" }), "2");
  s = addEntry(s, entry({ date: "2026-12-03", passed: true, data_category: "fundamental", idea: "i3" }), "3");
  s = addEntry(s, entry({ date: "2026-12-08", passed: false, data_category: "news", idea: "i4" }), "4");
  const st = journalStats(s.journal);
  assert.equal(st.total, 4);
  assert.equal(st.passed, 3);
  assert.equal(st.dataCategoriesPassed, 2, "price (không phân biệt hoa thường) + fundamental; news chưa qua");
  assert.deepEqual(st.weeks, [{ week: "2026-11-30", tried: 3, passed: 3 }, { week: "2026-12-07", tried: 1, passed: 0 }]);
});

test("luyện trình bày chỉ chọn alpha đã qua", () => {
  assert.equal(pickPresentation([{ ...entry(), id: "1" }]), null);
  const list = [{ ...entry({ passed: false }), id: "1" }, { ...entry({ passed: true, idea: "b" }), id: "2" }];
  assert.equal(pickPresentation(list, () => 0.99)?.id, "2");
});

test("export rồi import giữ nguyên dữ liệu; file lạ bị từ chối bằng thông báo tiếng Việt", () => {
  let s = addEntry(emptyQuantState(), entry({ passed: true }), "1");
  s = recordAttempt(s, "p1", { correct: false, seconds: 30 }, "2026-12-02");
  s = tick(s, "2026-12", "Làm 20 bài", true);
  const text = exportQuantJson(s, new Date("2026-12-02T10:00:00Z"));
  assert.deepEqual(importQuantJson(text), s);
  assert.deepEqual(importQuantJson(JSON.stringify(s)), s, "state trần cũng được");
  assert.throws(() => importQuantJson("không phải json"), /JSON/);
  assert.throws(() => importQuantJson(JSON.stringify({ hello: 1 })), /Quant/);
  assert.throws(() => importQuantJson(JSON.stringify({ version: 99 })), /mới hơn/);
  assert.throws(() => importQuantJson(JSON.stringify({ app: "ai-daily", state: emptyState() })), /Quant/, "bản xuất AI/Ops không nhập nhầm vào Quant");
});

test("CSV: có BOM, thoát dấu phẩy/ngoặc kép/xuống dòng, chặn công thức Excel", () => {
  const s = addEntry(emptyQuantState(), entry({ expression: '-rank(a, "b")', why: "dòng 1\ndòng 2", passed: true }), "1");
  const csv = journalCsv(s.journal);
  assert.ok(csv.startsWith("﻿date,idea,"));
  assert.match(csv, /"'-rank\(a, ""b""\)"/);
  assert.match(csv, /"dòng 1\ndòng 2"/);
  assert.match(csv, /,pass,/);
  const num = journalCsv(addEntry(emptyQuantState(), entry({ drawdown: -0.05 }), "2").journal);
  assert.match(num, /,-0\.05,/, "số âm không bị thêm dấu nháy");
});

test("điểm thi thử theo tuần và ghi bài sai vào hàng ôn", () => {
  let s = emptyQuantState();
  const r = (id: string, date: string, score: number) => ({ id, date, score, total: 10, seconds: 2000, answers: [{ slug: `p${id}`, correct: score > 5 }] });
  s = recordMock(s, r("1", "2026-12-01", 6), "2026-12-01");
  s = recordMock(s, r("2", "2026-12-03", 8), "2026-12-03");
  s = recordMock(s, r("3", "2026-12-09", 3), "2026-12-09");
  assert.deepEqual(weeklyMockScores(s.mocks), [{ week: "2026-11-30", avg: 0.7, count: 2 }, { week: "2026-12-07", avg: 0.3, count: 1 }]);
  assert.deepEqual(dueProblems(s, "2026-12-10"), ["p3"]);
});

test("nhắc xuất sao lưu", () => {
  const s = addEntry(emptyQuantState(), entry(), "1");
  assert.equal(exportReminder(emptyQuantState(), "2026-12-02", true), null, "chưa có dữ liệu thì không nhắc");
  assert.match(exportReminder(s, "2026-12-02", false)!, /chưa từng xuất/);
  const done = { ...s, last_export: "2026-12-02T01:00:00.000Z" };
  assert.equal(exportReminder(done, "2026-12-02", true), null, "vừa xuất hôm nay");
  assert.equal(exportReminder(done, "2026-12-05", false), null);
  assert.match(exportReminder(done, "2026-12-06", true)!, /Chủ nhật/);
  assert.match(exportReminder(done, "2026-12-10", false)!, /8 ngày/);
});

test("checklist tháng", () => {
  let s = tick(emptyQuantState(), "2026-12", "A", true);
  assert.equal(isTicked(s, "2026-12", "A"), true);
  assert.equal(isTicked(s, "2027-01", "A"), false);
  s = tick(s, "2026-12", "A", false);
  assert.deepEqual(s.checklist, {});
});

test("ghi chú BRAIN theo alpha: lưu, xóa khi rỗng, giới hạn độ dài, nằm trong export và import", async () => {
  const { setAlphaNote: set } = await import("../src/lib/quant-state.ts");
  let s = set(emptyQuantState(), "dao-chieu-5-ngay", "Trong BRAIN: dùng ts_delta thay delta");
  assert.equal(s.alpha_notes["dao-chieu-5-ngay"], "Trong BRAIN: dùng ts_delta thay delta");
  assert.deepEqual(importQuantJson(exportQuantJson(s)).alpha_notes, s.alpha_notes);
  assert.equal(set(s, "dao-chieu-5-ngay", "   ").alpha_notes["dao-chieu-5-ngay"], undefined);
  assert.equal(set(emptyQuantState(), "x", "a".repeat(9000)).alpha_notes.x.length, 5000);
  assert.deepEqual(normalizeQuant({ alpha_notes: { a: 5, b: "ok", c: "" } }).alpha_notes, { b: "ok" });
  assert.deepEqual(emptyQuantState().alpha_notes, {});
  s = set(s, "khac", "ghi chú khác");
  assert.deepEqual(Object.keys(s.alpha_notes).sort(), ["dao-chieu-5-ngay", "khac"]);
});
