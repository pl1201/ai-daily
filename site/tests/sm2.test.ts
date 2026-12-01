import assert from "node:assert/strict";
import { test } from "node:test";
import { addDays, isDue, newCard, review } from "../src/lib/sm2.ts";

const D0 = "2026-12-01";

test("addDays qua cuối tháng/năm", () => {
  assert.equal(addDays("2026-12-31", 1), "2027-01-01");
  assert.equal(addDays("2026-03-01", -1), "2026-02-28");
});

test("chuỗi trả lời Tốt (q=4): 1, 6, 15, 38 ngày; ease giữ 2.5", () => {
  let c = newCard(D0);
  const seen: number[] = [];
  let day = D0;
  for (let i = 0; i < 4; i++) {
    c = review(c, 4, day);
    seen.push(c.interval);
    day = c.due;
  }
  assert.deepEqual(seen, [1, 6, 15, 38]); // 15*2.5 = 37.5 -> 38
  assert.equal(c.ease, 2.5);
  assert.equal(c.state, "mastered"); // >= 21 ngày
});

test("q=5 tăng ease 0.1; q=3 giảm 0.14 (tính tay: 2.5 + 0.1 - 2*(0.08+2*0.02) = 2.36)", () => {
  assert.equal(review(newCard(D0), 5, D0).ease, 2.6);
  assert.equal(review(newCard(D0), 3, D0).ease, 2.36);
});

test("ease không xuống dưới 1.3", () => {
  let c = newCard(D0);
  for (let i = 0; i < 30; i++) c = review(c, 3, c.due);
  assert.equal(c.ease, 1.3);
});

test("quên (q<3): ôn lại ngày mai, reps về 0, lapses tăng, ease giữ nguyên", () => {
  let c = review(review(newCard(D0), 4, D0), 4, "2026-12-02");
  assert.equal(c.state, "review");
  const before = c.ease;
  c = review(c, 1, "2026-12-08");
  assert.equal(c.interval, 1);
  assert.equal(c.due, "2026-12-09");
  assert.equal(c.reps, 0);
  assert.equal(c.lapses, 1);
  assert.equal(c.ease, before);
  assert.equal(c.state, "learning");
});

test("thẻ đã thuộc mà quên thì rơi về 'review', không về 'learning'", () => {
  let c = newCard(D0);
  for (let i = 0; i < 4; i++) c = review(c, 4, c.due);
  assert.equal(c.state, "mastered");
  assert.equal(review(c, 0, c.due).state, "review");
});

test("trạng thái đi new -> learning -> review", () => {
  const a = review(newCard(D0), 4, D0);
  assert.equal(a.state, "learning");
  assert.equal(review(a, 4, a.due).state, "review");
});

test("review không sửa thẻ gốc và từ chối q không hợp lệ", () => {
  const c = newCard(D0);
  review(c, 4, D0);
  assert.equal(c.reps, 0);
  assert.throws(() => review(c, 6, D0), RangeError);
  assert.throws(() => review(c, 2.5, D0), RangeError);
});

test("isDue: đến hạn hoặc quá hạn", () => {
  const c = review(newCard(D0), 4, D0); // due 2026-12-02
  assert.equal(isDue(c, "2026-12-01"), false);
  assert.equal(isDue(c, "2026-12-02"), true);
  assert.equal(isDue(c, "2026-12-10"), true);
});
