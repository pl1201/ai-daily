import assert from "node:assert/strict";
import { test } from "node:test";
import { loadPlan } from "../src/lib/quant-plan-load.ts";
import { answerMatches, mulberry32, parseAnswer, pickMock, targetStatus, type ProblemMeta } from "../src/lib/quant-mock.ts";
import { emptyQuantState, recordAttempt } from "../src/lib/quant-state.ts";

const cfg = loadPlan("../quant/plan.yaml").mock;
const topics = Object.keys(cfg.topic_weights);
const problems: ProblemMeta[] = Array.from({ length: 40 }, (_, i) => ({
  slug: `p${String(i).padStart(2, "0")}`, title: `Bài ${i}`, topic: topics[i % topics.length], difficulty: 2, target_minutes: 5, answer_value: 0.5,
}));
const TODAY = "2026-12-10";

test("đề thi thử: đủ số câu, không lặp, tái hiện được với cùng seed", () => {
  const a = pickMock(problems, cfg, emptyQuantState(), TODAY, mulberry32(7));
  const b = pickMock(problems, cfg, emptyQuantState(), TODAY, mulberry32(7));
  assert.equal(a.length, cfg.questions);
  assert.equal(new Set(a).size, a.length);
  assert.deepEqual(a, b);
  assert.notDeepEqual(a, pickMock(problems, cfg, emptyQuantState(), TODAY, mulberry32(8)));
});

test("kho nhỏ hơn số câu thì lấy hết; kho rỗng thì không có câu", () => {
  assert.equal(pickMock(problems.slice(0, 4), cfg, emptyQuantState(), TODAY, mulberry32(1)).length, 4);
  assert.deepEqual(pickMock([], cfg, emptyQuantState(), TODAY, mulberry32(1)), []);
});

test("trọng số: bài từng làm sai được chọn thường xuyên hơn rõ rệt", () => {
  // Cả kho đều đã làm đúng, riêng p00 và p01 làm sai: chúng phải xuất hiện nhiều hơn mức trung bình.
  let s = emptyQuantState();
  for (const p of problems) s = recordAttempt(s, p.slug, { correct: !["p00", "p01"].includes(p.slug), seconds: 60 }, "2026-12-01");
  const trials = 2000;
  const count: Record<string, number> = {};
  const rand = mulberry32(42);
  for (let i = 0; i < trials; i++) for (const slug of pickMock(problems, cfg, s, "2026-12-02", rand)) count[slug] = (count[slug] ?? 0) + 1;
  const wrongRate = ((count.p00 ?? 0) + (count.p01 ?? 0)) / 2 / trials;
  const others = problems.filter((p) => !["p00", "p01"].includes(p.slug) && p.topic === problems[0].topic);
  const otherRate = others.reduce((n, p) => n + (count[p.slug] ?? 0), 0) / others.length / trials;
  assert.ok(wrongRate > otherRate * 1.5, `sai ${wrongRate.toFixed(3)} vs thường ${otherRate.toFixed(3)}`);
});

test("trọng số: chủ đề nặng hơn được chọn nhiều hơn, bài chưa làm nhiều hơn bài đã làm đúng", () => {
  const rand = mulberry32(5);
  const byTopic: Record<string, number> = {};
  for (let i = 0; i < 1500; i++) {
    for (const slug of pickMock(problems, cfg, emptyQuantState(), TODAY, rand)) {
      const t = problems.find((p) => p.slug === slug)!.topic;
      byTopic[t] = (byTopic[t] ?? 0) + 1;
    }
  }
  assert.ok(byTopic["conditional-bayes"] > byTopic["brainteaser"] * 1.5, JSON.stringify(byTopic));

  let s = emptyQuantState();
  for (const p of problems.slice(0, 20)) s = recordAttempt(s, p.slug, { correct: true, seconds: 30 }, "2026-12-01");
  let seen = 0, unseen = 0;
  for (let i = 0; i < 1000; i++) for (const slug of pickMock(problems, cfg, s, TODAY, rand)) (slug < "p20" ? seen++ : unseen++);
  assert.ok(unseen > seen, `chưa làm ${unseen} > đã làm ${seen}`);
});

test("đọc đáp án: phân số, thập phân, dấu phẩy, phần trăm; rác thì null", () => {
  assert.equal(parseAnswer("1/4"), 0.25);
  assert.equal(parseAnswer(" 2 / 7 "), 2 / 7);
  assert.equal(parseAnswer("0,25"), 0.25);
  assert.equal(parseAnswer("25%"), 0.25);
  assert.equal(parseAnswer("-3"), -3);
  assert.equal(parseAnswer("1/0"), null);
  assert.equal(parseAnswer("abc"), null);
  assert.equal(parseAnswer(""), null);
});

test("chấm đáp án: chấp nhận làm tròn hợp lý, từ chối sai thật", () => {
  assert.equal(answerMatches("2/7", 2 / 7), true);
  assert.equal(answerMatches("0.2857", 2 / 7), true);
  assert.equal(answerMatches("0.29", 2 / 7), false);
  assert.equal(answerMatches("3", 3), true);
  assert.equal(answerMatches("4", 3), false);
  assert.equal(answerMatches("0.0003", 0), true);
  assert.equal(answerMatches("", 0.5), false);
});

test("mục tiêu thi thử: chỉ áp dụng từ target_from", () => {
  assert.equal(targetStatus(cfg, "2027-03-31", null).active, false);
  assert.equal(targetStatus(cfg, "2027-04-01", null).active, true);
  assert.equal(targetStatus(cfg, "2027-04-01", { score: 7, total: 10 }).met, true);
  assert.equal(targetStatus(cfg, "2027-04-01", { score: 6, total: 10 }).met, false);
});
