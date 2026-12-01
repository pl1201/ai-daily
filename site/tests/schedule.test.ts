import assert from "node:assert/strict";
import { readFileSync } from "node:fs";
import { test } from "node:test";
import { dayNumber, schedule, todayVN } from "../src/lib/schedule.ts";

// File này do Python sinh (tests/test_lessons.py); hai bên phải cho cùng kết quả.
const golden = JSON.parse(readFileSync(new URL("../../tests/golden/schedule.json", import.meta.url), "utf-8"));

test("khớp golden của Python cho mọi ngày và mọi bộ track ưu tiên", () => {
  assert.ok(golden.cases.length >= 40);
  for (const c of golden.cases) {
    assert.equal(schedule(golden.lessons, c.date, c.tracks), c.expect, `${c.date} tracks=${JSON.stringify(c.tracks)}`);
  }
});

test("dayNumber: mốc 2026-01-01 là 0, ngày trước mốc âm", () => {
  assert.equal(dayNumber("2026-01-01"), 0);
  assert.equal(dayNumber("2026-01-02"), 1);
  assert.equal(dayNumber("2025-12-31"), -1);
});

test("không có bài thì trả null", () => {
  assert.equal(schedule([], "2026-12-01"), null);
  assert.equal(schedule(golden.lessons, "2026-12-01", ["linux-networking"]), null);
});

test("todayVN: 17:00 UTC đã là ngày hôm sau ở Việt Nam", () => {
  assert.equal(todayVN(new Date("2026-12-01T16:59:00Z")), "2026-12-01");
  assert.equal(todayVN(new Date("2026-12-01T17:00:00Z")), "2026-12-02");
});
