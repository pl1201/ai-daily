import assert from "node:assert/strict";
import { test } from "node:test";
import {
  STORAGE_KEY,
  addTermCard,
  emptyState,
  exportJson,
  gradeCard,
  importJson,
  load,
  normalize,
  recordQuiz,
  save,
} from "../src/lib/state.ts";
import { displayStreak, emptyStreak, recordCompletion } from "../src/lib/streak.ts";

test("streak: ngày liên tiếp cộng dồn, cùng ngày không cộng thêm", () => {
  let s = recordCompletion(emptyStreak(), "2026-12-01");
  s = recordCompletion(s, "2026-12-01");
  assert.equal(s.current, 1);
  s = recordCompletion(s, "2026-12-02");
  s = recordCompletion(s, "2026-12-03");
  assert.deepEqual(s, { current: 3, best: 3, last_day: "2026-12-03" });
});

test("streak: bỏ lỡ một ngày thì quay về 1 nhưng giữ best", () => {
  let s = { current: 5, best: 5, last_day: "2026-12-01" };
  s = recordCompletion(s, "2026-12-03");
  assert.deepEqual(s, { current: 1, best: 5, last_day: "2026-12-03" });
});

test("streak: qua ranh giới tháng và năm", () => {
  const s = recordCompletion({ current: 2, best: 2, last_day: "2026-12-31" }, "2027-01-01");
  assert.equal(s.current, 3);
});

test("displayStreak: hiện 0 khi đã đứt dù chưa ghi lại", () => {
  const s = { current: 4, best: 4, last_day: "2026-12-01" };
  assert.equal(displayStreak(s, "2026-12-01"), 4);
  assert.equal(displayStreak(s, "2026-12-02"), 4); // hôm nay chưa học nhưng chưa đứt
  assert.equal(displayStreak(s, "2026-12-03"), 0);
  assert.equal(displayStreak(emptyStreak(), "2026-12-03"), 0);
});

test("recordQuiz: câu sai thành thẻ đến hạn hôm nay, câu đúng thì không; streak tăng", () => {
  const s = recordQuiz(
    emptyState(),
    "mlops/x",
    [
      { index: 0, correct: true },
      { index: 1, correct: false },
      { index: 2, correct: false },
    ],
    "2026-12-01",
  );
  assert.deepEqual(Object.keys(s.cards).sort(), ["quiz:mlops/x:1", "quiz:mlops/x:2"]);
  assert.equal(s.cards["quiz:mlops/x:1"].due, "2026-12-01");
  assert.deepEqual(s.quiz_log["mlops/x"], { date: "2026-12-01", correct: 1, total: 3 });
  assert.equal(s.streak.current, 1);
});

test("recordQuiz: sai lại thẻ đã có thì tính là quên", () => {
  let s = recordQuiz(emptyState(), "a/b", [{ index: 0, correct: false }], "2026-12-01");
  s = gradeCard(s, "quiz:a/b:0", 4, "2026-12-01");
  s = gradeCard(s, "quiz:a/b:0", 4, "2026-12-02");
  assert.equal(s.cards["quiz:a/b:0"].state, "review");
  s = recordQuiz(s, "a/b", [{ index: 0, correct: false }], "2026-12-08");
  assert.equal(s.cards["quiz:a/b:0"].interval, 1);
  assert.equal(s.cards["quiz:a/b:0"].lapses, 1);
});

test("gradeCard với thẻ không tồn tại không làm gì; addTermCard không ghi đè", () => {
  const s0 = emptyState();
  assert.equal(gradeCard(s0, "nope", 4, "2026-12-01"), s0);
  let s = addTermCard(s0, "kv-cache", "2026-12-01");
  s = gradeCard(s, "term:kv-cache", 4, "2026-12-01");
  const again = addTermCard(s, "kv-cache", "2026-12-05");
  assert.equal(again.cards["term:kv-cache"].reps, 1);
});

test("export rồi import cho lại đúng trạng thái", () => {
  let s = recordQuiz(emptyState(), "a/b", [{ index: 0, correct: false }], "2026-12-01");
  s = { ...s, saved: { abc: { saved_at: "2026-12-01", snapshot: { title: "t", url: "https://x.test", source: "hn" } } } };
  assert.deepEqual(importJson(exportJson(s)), s);
  assert.deepEqual(importJson(JSON.stringify(s)), s); // state trần cũng được
});

test("import từ chối rác và phiên bản mới hơn bằng thông điệp tiếng Việt", () => {
  assert.throws(() => importJson("{không phải json"), /JSON/);
  assert.throws(() => importJson('{"hello":1}'), /bản xuất/);
  assert.throws(() => importJson('{"version":99}'), /phiên bản mới hơn/);
});

test("normalize chịu được dữ liệu thiếu hoặc hỏng", () => {
  assert.deepEqual(normalize(null), emptyState());
  assert.deepEqual(normalize("x"), emptyState());
  const s = normalize({ cards: { ok: { ease: 2.5, interval: 1, due: "2026-12-01" }, bad: { due: 5 } }, streak: { current: "z" } });
  assert.deepEqual(Object.keys(s.cards), ["ok"]);
  assert.equal(s.streak.current, 0);
  assert.equal(s.cards.ok.state, "learning");
});

test("load/save qua storage giả; storage hỏng không ném lỗi", () => {
  const mem = new Map<string, string>();
  const fake = { getItem: (k: string) => mem.get(k) ?? null, setItem: (k: string, v: string) => void mem.set(k, v) };
  const s = recordQuiz(emptyState(), "a/b", [{ index: 0, correct: false }], "2026-12-01");
  assert.equal(save(s, fake), true);
  assert.ok(mem.has(STORAGE_KEY));
  assert.deepEqual(load(fake), s);

  const broken = { getItem: () => { throw new Error("blocked"); }, setItem: () => { throw new Error("full"); } };
  assert.deepEqual(load(broken), emptyState());
  assert.equal(save(s, broken), false);
  assert.equal(save(s, null), false);
  assert.deepEqual(load({ getItem: () => "{rác" }), emptyState());
});
