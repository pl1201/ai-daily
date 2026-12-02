import assert from "node:assert/strict";
import { readFileSync } from "node:fs";
import { test } from "node:test";
import { STREAK_WARN, failureStreaks } from "../src/lib/health.ts";
import { loadPlan } from "../src/lib/quant-plan-load.ts";
import { buildSession, progress, summary, sessionGroup, type ProblemRef } from "../src/lib/quant-session.ts";
import { addEntry, emptyQuantState, markExported, recordAttempt, tick, type QuantState } from "../src/lib/quant-state.ts";
import { CRITERIA, approveCommand, isReady, refOf } from "../src/lib/review-checklist.ts";
import { dataAgeHours, staleMessage } from "../src/lib/update-schedule.ts";
import { toggleReview } from "../src/lib/quant-state.ts";

// ------------------------------------------------------------------ ngày lỗi liên tiếp (golden dùng chung với Python)
const golden = JSON.parse(readFileSync("../tests/golden/failure_streaks.json", "utf-8"));
for (const c of golden.cases) {
  test(`golden ngày lỗi liên tiếp: ${c.name}`, () => assert.deepEqual(failureStreaks(c.days), c.streaks));
}
test("ngưỡng cảnh báo là 3 ngày, giống Python", () => assert.equal(STREAK_WARN, 3));

// ------------------------------------------------------------------ tuổi dữ liệu
test("cảnh báo dữ liệu cũ: im lặng trong ngưỡng 30 giờ, nói rõ số giờ hoặc ngày khi quá", () => {
  const gen = "2026-12-02T00:10:00Z";
  assert.equal(dataAgeHours(gen, new Date("2026-12-02T10:10:00Z")), 10);
  assert.equal(staleMessage(gen, new Date("2026-12-03T05:00:00Z")), null, "29 giờ: còn trong ngưỡng");
  assert.match(staleMessage(gen, new Date("2026-12-03T07:00:00Z"))!, /30 giờ|31 giờ/);
  assert.match(staleMessage(gen, new Date("2026-12-05T00:10:00Z"))!, /3 ngày tuổi/);
  assert.equal(staleMessage("không phải ngày", new Date()), null, "dữ liệu lỗi thì không báo bậy");
});

// ------------------------------------------------------------------ duyệt nội dung
test("tiêu chí duyệt: đủ mới sẵn sàng; lệnh chỉ chứa tên an toàn", () => {
  assert.equal(isReady("alpha", undefined), false);
  assert.equal(isReady("alpha", CRITERIA.alpha.map((c) => c.id)), true);
  assert.equal(isReady("alpha", ["idea", "explain"]), false);
  assert.equal(approveCommand([]), "");
  assert.equal(approveCommand([refOf("lesson", "mlops/ci-cd-for-ml-pipelines"), refOf("problem", "nam-canh-cua")]), 'make approve ARGS="lesson:mlops/ci-cd-for-ml-pipelines problem:nam-canh-cua"');
  assert.equal(approveCommand(['alpha:x"; rm -rf /', "lesson:../../etc", "alpha:ok-name"]), 'make approve ARGS="alpha:ok-name"', "tên có ký tự lạ bị loại, không chèn được lệnh");
  const s = toggleReview(emptyQuantState(), "alpha:a", "idea", true);
  assert.deepEqual(s.review, { "alpha:a": ["idea"] });
  assert.deepEqual(toggleReview(s, "alpha:a", "idea", false).review, {});
});

// ------------------------------------------------------------------ buổi học dẫn đường
const plan = loadPlan("../quant/plan.yaml");
const problems: ProblemRef[] = [
  { slug: "a-bai", title: "Bài A", topic: "conditional-bayes" },
  { slug: "b-bai", title: "Bài B", topic: "statistics" },
  { slug: "c-bai", title: "Bài C", topic: "martingale" },
];
const build = (today: string, state: QuantState = emptyQuantState(), pod: string | null = "a-bai") =>
  buildSession({ plan, state, today, base: "/ai-daily", problems, podSlug: pod });
const ids = (s: ReturnType<typeof build>) => s.steps.map((x) => x.id);

test("thứ Hai: ôn đến hạn, bài của ngày, bài mới, thi thử tùy chọn; ban đầu chưa xong gì (trừ ôn khi không có bài đến hạn)", () => {
  const s = build("2026-11-30"); // thứ Hai
  assert.equal(s.weekday, "mon");
  assert.deepEqual(ids(s), ["review-due", "problem-of-day", "extra-problem", "mock"]);
  assert.equal(s.focus, "Xác suất và thống kê");
  assert.equal(s.steps[0].done, true, "không có bài đến hạn thì bước ôn xong sẵn");
  assert.equal(s.steps[1].href, "/ai-daily/quant/problem/a-bai");
  assert.equal(s.steps.find((x) => x.id === "mock")!.optional, true);
  assert.deepEqual(progress(s.steps), { done: 1, total: 3 });
});

test("bước tự nhận biết xong từ dữ liệu thật: làm bài, nhật ký, sao lưu", () => {
  let st = recordAttempt(emptyQuantState(), "a-bai", { correct: true, seconds: 60 }, "2026-11-30");
  let s = build("2026-11-30", st);
  assert.equal(s.steps.find((x) => x.id === "problem-of-day")!.done, true);
  assert.equal(s.steps.find((x) => x.id === "extra-problem")!.done, false);
  st = recordAttempt(st, "c-bai", { correct: false, seconds: 60 }, "2026-11-30");
  s = build("2026-11-30", st);
  assert.equal(s.steps.find((x) => x.id === "extra-problem")!.done, true);
  assert.equal(s.steps.find((x) => x.id === "review-due")!.done, true);

  const tue = "2026-12-01";
  assert.deepEqual(ids(build(tue)), ["review-due", "pick-idea", "journal"]);
  const withEntry = addEntry(emptyQuantState(), { date: tue, idea: "Ý", expression: "x", settings: "", data_category: "", sharpe: null, fitness: null, turnover: null, drawdown: null, max_corr: null, passed: false, why: "", next: "" }, "e1");
  assert.equal(build(tue, withEntry).steps.find((x) => x.id === "journal")!.done, true);
  assert.equal(build(tue).steps.find((x) => x.id === "journal")!.done, false);
});

test("bài đến hạn đứng đầu, trỏ tới bài đó, và xong khi đã làm lại trong ngày", () => {
  let st = recordAttempt(emptyQuantState(), "b-bai", { correct: false, seconds: 5 }, "2026-11-29"); // sai hôm trước: đến hạn 30/11
  const s = build("2026-11-30", st);
  assert.equal(s.steps[0].id, "review-due");
  assert.equal(s.steps[0].done, false);
  assert.match(s.steps[0].title, /Ôn 1 bài/);
  assert.equal(s.steps[0].href, "/ai-daily/quant/problem/b-bai");
  st = recordAttempt(st, "b-bai", { correct: true, seconds: 5 }, "2026-11-30");
  assert.equal(build("2026-11-30", st).steps[0].done, true);
});

test("bước tick tay lưu bằng checklist theo ngày; mỗi thứ có bước riêng", () => {
  const fri = "2026-12-04";
  let s = build(fri);
  assert.deepEqual(ids(s), ["review-due", "read-finance", "read-news", "unknowns"]);
  assert.equal(s.steps[1].done, false);
  const st = tick(emptyQuantState(), sessionGroup(fri), "read-finance", true);
  s = build(fri, st);
  assert.equal(s.steps.find((x) => x.id === "read-finance")!.done, true);
  assert.equal(build("2026-12-02").steps.some((x) => x.id === "stats-problem"), true, "thứ Tư có bài thống kê");
  assert.deepEqual(ids(build("2026-12-05")), ["review-due", "brain-2h", "journal"]);
  const sun = "2026-12-06";
  assert.deepEqual(ids(build(sun)), ["review-due", "reread", "backup", "checklist"]);
  assert.equal(build(sun).steps.find((x) => x.id === "backup")!.done, false);
  assert.equal(build(sun, markExported(emptyQuantState(), new Date("2026-12-06T10:00:00Z"))).steps.find((x) => x.id === "backup")!.done, true);
});

test("ngoài lộ trình vẫn có buổi học tự do; không có bài của ngày thì bỏ bước đó", () => {
  const before = build("2026-11-10");
  assert.equal(before.state, "before");
  assert.ok(ids(before).includes("problem-of-day"));
  assert.equal(build("2027-06-01").focus, "Đã kết thúc");
  assert.ok(!ids(build("2026-11-30", emptyQuantState(), null)).includes("problem-of-day"));
});

test("tổng kết cuối buổi đếm đúng số lượt làm, đúng, mục nhật ký", () => {
  let st = recordAttempt(emptyQuantState(), "a-bai", { correct: true, seconds: 1 }, "2026-11-30");
  st = recordAttempt(st, "b-bai", { correct: false, seconds: 1 }, "2026-11-30");
  st = recordAttempt(st, "c-bai", { correct: true, seconds: 1 }, "2026-11-29");
  assert.deepEqual(summary(st, "2026-11-30"), { attempts: 2, correct: 1, journal: 0, passed: 0 });
});
