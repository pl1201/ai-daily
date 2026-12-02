import assert from "node:assert/strict";
import { readFileSync } from "node:fs";
import { test } from "node:test";
import { loadPlan } from "../src/lib/quant-plan-load.ts";
import { checklistFor, currentPhase, nextMilestone, planState, problemOfDay, snapshot, todayTasks, weekStart, weekdayKey } from "../src/lib/quant-plan.ts";

const plan = loadPlan("../quant/plan.yaml");
const golden = JSON.parse(readFileSync("../tests/golden/quant_plan.json", "utf-8"));

test("golden: TypeScript khớp Python cho mọi ngày mẫu", () => {
  for (const c of golden.cases) {
    const { problem, ...expected } = c;
    assert.deepEqual(snapshot(plan, c.day), expected, c.day);
    assert.equal(problemOfDay(golden.slugs, plan, c.day), problem, `${c.day} problem`);
  }
});

test("ngày đầu và ngày cuối lộ trình", () => {
  assert.equal(planState(plan, "2026-11-23"), "active");
  assert.equal(currentPhase(plan, "2026-11-23")?.id, "nen-tang");
  assert.equal(planState(plan, "2027-05-23"), "active");
  assert.equal(currentPhase(plan, "2027-05-23")?.id, "iqc");
  assert.equal(todayTasks(plan, "2026-11-22"), null);
  assert.equal(todayTasks(plan, "2027-05-24"), null);
});

test("mốc gần nhất: đúng ngày mốc vẫn tính, mốc không có ngày bị bỏ qua, hết mốc thì null", () => {
  assert.equal(nextMilestone(plan, "2026-12-20")?.date, "2026-12-20");
  assert.equal(nextMilestone(plan, "2026-12-21")?.date, "2027-01-17");
  assert.equal(nextMilestone(plan, "2027-05-24"), null);
  assert.ok(plan.milestones.some((m) => m.date === null), "plan có mốc IQC chưa có ngày");
});

test("thứ trong tuần và đầu tuần", () => {
  assert.equal(weekdayKey("2026-11-23"), "mon");
  assert.equal(weekdayKey("2027-05-23"), "sun");
  assert.equal(weekStart("2026-12-02"), "2026-11-30");
  assert.equal(weekStart("2026-11-29"), "2026-11-23");
});

test("checklist tháng", () => {
  assert.equal(checklistFor(plan, "2026-12-02")?.id, "2026-12");
  assert.equal(checklistFor(plan, "2030-01-01"), null);
});

test("bài của ngày: rỗng thì null, xoay vòng và chịu được ngày trước khi bắt đầu", () => {
  assert.equal(problemOfDay([], plan, "2026-12-02"), null);
  const slugs = ["b", "a", "c"];
  assert.equal(problemOfDay(slugs, plan, "2026-11-23"), "a");
  assert.equal(problemOfDay(slugs, plan, "2026-11-22"), "c");
});
