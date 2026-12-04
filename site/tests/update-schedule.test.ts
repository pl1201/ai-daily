import assert from "node:assert/strict";
import { readFileSync } from "node:fs";
import { test } from "node:test";
import { UPDATE_CRONS_UTC, UPDATE_SLOTS_VN, formatNextUpdate, missedTodayMessage, nextUpdate } from "../src/lib/update-schedule.ts";

const vn = (iso: string) => new Date(`${iso}+07:00`);

test("khớp mọi dòng cron trong workflow daily, và cron UTC = giờ VN trừ 7", () => {
  const yml = readFileSync("../.github/workflows/daily.yml", "utf-8");
  const crons = [...yml.matchAll(/cron: "([^"]+)"/g)].map((m) => m[1]);
  assert.deepEqual(crons, [...UPDATE_CRONS_UTC]);
  for (const [i, c] of UPDATE_CRONS_UTC.entries()) {
    const [min, hourUtc] = c.split(" ").map(Number);
    const [h, m] = UPDATE_SLOTS_VN[i].split(":").map(Number);
    assert.equal((hourUtc + 7) % 24, h, c);
    assert.equal(min, m, c);
  }
});

test("đã có dữ liệu hôm nay: lần kế tiếp là 07:07 ngày mai", () => {
  assert.deepEqual(nextUpdate(vn("2026-12-03T08:00:00"), "2026-12-03"), { date: "2026-12-04", time: "07:07" });
  assert.deepEqual(nextUpdate(vn("2026-12-03T07:10:00"), "2026-12-03"), { date: "2026-12-04", time: "07:07" });
});

test("chưa có dữ liệu hôm nay: lần kế tiếp là lượt còn lại trong sáng, hết lượt thì sang mai", () => {
  const y = "2026-12-02";
  assert.deepEqual(nextUpdate(vn("2026-12-03T06:00:00"), y), { date: "2026-12-03", time: "07:07" });
  assert.deepEqual(nextUpdate(vn("2026-12-03T07:20:00"), y), { date: "2026-12-03", time: "07:37" });
  assert.deepEqual(nextUpdate(vn("2026-12-03T08:00:00"), y), { date: "2026-12-03", time: "09:17" });
  assert.deepEqual(nextUpdate(vn("2026-12-03T16:00:00"), y), { date: "2026-12-04", time: "07:07" });
  assert.deepEqual(nextUpdate(vn("2026-12-31T23:59:00"), "2026-12-31"), { date: "2027-01-01", time: "07:07" }, "qua năm mới");
});

test("không biết ngày dữ liệu (trang khác): như trước, trước 07:07 là hôm nay", () => {
  assert.deepEqual(nextUpdate(vn("2026-12-03T06:59:00")), { date: "2026-12-03", time: "07:07" });
  assert.deepEqual(nextUpdate(vn("2026-12-03T06:59:00"), null), { date: "2026-12-03", time: "07:07" });
});

test("không phụ thuộc múi giờ của máy: tính theo UTC", () => {
  assert.equal(formatNextUpdate(new Date("2026-12-01T23:30:00Z"), "2026-12-01"), "07:07 ngày 02/12/2026"); // 06:30 VN
  assert.equal(formatNextUpdate(new Date("2026-12-02T00:30:00Z"), "2026-12-02"), "07:07 ngày 03/12/2026"); // 07:30 VN, đã có
});

test("báo bản tin sáng nay chưa có: chỉ khi đã qua 07:37 và dữ liệu là ngày cũ", () => {
  assert.equal(missedTodayMessage(vn("2026-12-03T07:30:00"), "2026-12-02"), null, "còn lượt 07:37");
  assert.match(missedTodayMessage(vn("2026-12-03T09:00:00"), "2026-12-02")!, /sáng nay \(03\/12\/2026\) chưa có.*02\/12\/2026/);
  assert.equal(missedTodayMessage(vn("2026-12-03T09:00:00"), "2026-12-03"), null);
  assert.equal(missedTodayMessage(vn("2026-12-03T09:00:00"), null), null);
});
