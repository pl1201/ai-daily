import assert from "node:assert/strict";
import { test } from "node:test";
import { fmtMinutes, opsMetrics, type DayRecord } from "../src/lib/ops-metrics.ts";

const day = (date: string, generated_at: string, trigger: string, sources: Record<string, string>): DayRecord => ({ date, generated_at, trigger, sources });

test("ngày thiếu, chuỗi ngày liên tiếp, số lượt theo lịch và chạy tay", () => {
  const m = opsMetrics([
    day("2026-12-01", "2026-12-01T03:00:00Z", "manual", { hn: "ok" }),
    day("2026-12-02", "2026-12-02T12:00:00Z", "manual", { hn: "ok" }),
    day("2026-12-04", "2026-12-04T00:47:00Z", "schedule", { hn: "failed" }),
    day("2026-12-05", "2026-12-05T07:13:00Z", "schedule", { hn: "ok" }),
  ]);
  assert.deepEqual(m.missing, ["2026-12-03"]);
  assert.equal(m.days, 4);
  assert.equal(m.span, 5);
  assert.equal(m.streak, 2, "4 và 5/12 liên tiếp; 3/12 thiếu");
  assert.equal(m.scheduled, 2);
  assert.equal(m.manual, 2);
});

test("độ trễ so với 07:07 giờ VN (00:07 UTC): trung vị và lớn nhất, chỉ tính lượt theo lịch", () => {
  const m = opsMetrics([
    day("2026-12-04", "2026-12-04T00:47:00Z", "schedule", {}), // trễ 40 phút
    day("2026-12-05", "2026-12-05T07:13:00Z", "schedule", {}), // trễ 7 giờ 6 phút
    day("2026-12-06", "2026-12-06T00:17:00Z", "schedule", {}), // trễ 10 phút
    day("2026-12-07", "2026-12-07T09:00:00Z", "manual", {}), // chạy tay: không tính
  ]);
  assert.equal(m.delayMedian, 40);
  assert.equal(m.delayMax, 426);
  assert.equal(fmtMinutes(426), "7 giờ 6 phút");
  assert.equal(fmtMinutes(40), "40 phút");
  assert.equal(fmtMinutes(null), "chưa có");
});

test("tỉ lệ thành công từng nguồn, bỏ qua 'skipped'; nguồn tệ nhất xếp trước", () => {
  const m = opsMetrics([
    day("2026-12-01", "x", "manual", { arxiv: "failed", hn: "ok", tg: "skipped" }),
    day("2026-12-02", "x", "manual", { arxiv: "ok", hn: "ok", tg: "skipped" }),
  ]);
  assert.deepEqual(m.sources.map((s) => [s.name, s.rate]), [["arxiv", 0.5], ["hn", 1], ["tg", null]]);
});

test("chưa có dữ liệu thì không vỡ", () => {
  const m = opsMetrics([]);
  assert.equal(m.days, 0);
  assert.equal(m.delayMedian, null);
  assert.deepEqual(m.missing, []);
});
