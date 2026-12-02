import assert from "node:assert/strict";
import { test } from "node:test";
import { nextIndex, shortcutAction } from "../src/lib/shortcuts.ts";

test("phím tắt cơ bản", () => {
  const a = (key: string) => shortcutAction({ key });
  assert.equal(a("j"), "next");
  assert.equal(a("k"), "prev");
  assert.equal(a("o"), "open");
  assert.equal(a("s"), "save");
  assert.equal(a("/"), "search");
  assert.equal(a("?"), "help");
  assert.equal(a("q"), "quant");
  assert.equal(shortcutAction({ key: "q", targetTag: "INPUT" }), null, "đang gõ thì không chuyển trang");
  assert.equal(shortcutAction({ key: "q", ctrlKey: true }), null);
  assert.equal(a("Escape"), "close");
  assert.equal(a("x"), null);
  assert.equal(a("Enter"), null); // giữ hành vi mặc định
});

test("không bắt phím khi đang gõ trong ô nhập", () => {
  for (const tag of ["INPUT", "textarea", "SELECT"]) {
    assert.equal(shortcutAction({ key: "j", targetTag: tag }), null, tag);
    assert.equal(shortcutAction({ key: "/", targetTag: tag }), null, tag);
  }
  assert.equal(shortcutAction({ key: "s", isContentEditable: true }), null);
  assert.equal(shortcutAction({ key: "j", targetTag: "BODY" }), "next");
});

test("Esc vẫn đóng được ngay cả khi đang ở trong ô nhập", () => {
  assert.equal(shortcutAction({ key: "Escape", targetTag: "INPUT" }), "close");
});

test("không chặn tổ hợp có Ctrl/Cmd/Alt", () => {
  assert.equal(shortcutAction({ key: "s", ctrlKey: true }), null);
  assert.equal(shortcutAction({ key: "j", metaKey: true }), null);
  assert.equal(shortcutAction({ key: "/", altKey: true }), null);
});

test("nextIndex: kẹp ở hai đầu và xử lý chưa chọn", () => {
  assert.equal(nextIndex(-1, "next", 5), 0);
  assert.equal(nextIndex(-1, "prev", 5), 4);
  assert.equal(nextIndex(0, "prev", 5), 0);
  assert.equal(nextIndex(4, "next", 5), 4);
  assert.equal(nextIndex(2, "next", 5), 3);
  assert.equal(nextIndex(2, "prev", 5), 1);
  assert.equal(nextIndex(0, "next", 0), -1);
});
