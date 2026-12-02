import assert from "node:assert/strict";
import { readFileSync } from "node:fs";
import { test } from "node:test";
import { UPDATE_CRON_UTC, formatNextUpdate, nextUpdate } from "../src/lib/update-schedule.ts";

test("khớp cron trong workflow daily", () => {
  const yml = readFileSync("../.github/workflows/daily.yml", "utf-8");
  assert.ok(yml.includes(`cron: "${UPDATE_CRON_UTC}"`), "dòng cron trong daily.yml phải khớp UPDATE_CRON_UTC");
  assert.equal(UPDATE_CRON_UTC, "7 0 * * *", "00:07 UTC = 07:07 giờ Việt Nam");
});

test("lần cập nhật kế tiếp: trước 07:07 là hôm nay, từ 07:07 là ngày mai", () => {
  const vn = (iso: string) => new Date(`${iso}+07:00`);
  assert.deepEqual(nextUpdate(vn("2026-12-02T06:59:00")), { date: "2026-12-02", time: "07:07" });
  assert.deepEqual(nextUpdate(vn("2026-12-02T07:06:59")), { date: "2026-12-02", time: "07:07" });
  assert.deepEqual(nextUpdate(vn("2026-12-02T07:07:00")), { date: "2026-12-03", time: "07:07" });
  assert.deepEqual(nextUpdate(vn("2026-12-02T23:59:00")), { date: "2026-12-03", time: "07:07" });
  assert.deepEqual(nextUpdate(vn("2026-12-31T20:00:00")), { date: "2027-01-01", time: "07:07" }, "qua năm mới");
  assert.deepEqual(nextUpdate(vn("2026-12-03T00:30:00")), { date: "2026-12-03", time: "07:07" }, "sau nửa đêm giờ VN vẫn là ngày VN mới");
});

test("không phụ thuộc múi giờ của máy: tính theo UTC", () => {
  assert.equal(formatNextUpdate(new Date("2026-12-01T23:30:00Z")), "07:07 ngày 02/12/2026"); // 06:30 giờ VN
  assert.equal(formatNextUpdate(new Date("2026-12-02T00:30:00Z")), "07:07 ngày 03/12/2026"); // 07:30 giờ VN
});
