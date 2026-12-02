// Phím tắt trên máy tính: j/k chuyển mục, o mở, s lưu, / tìm kiếm, ? xem danh sách.
// Phần quyết định (thuần hàm) tách riêng để test bằng `node --test`.

export type ShortcutAction = "next" | "prev" | "open" | "save" | "search" | "quant" | "help" | "close" | null;

export interface KeyInfo {
  key: string;
  ctrlKey?: boolean;
  metaKey?: boolean;
  altKey?: boolean;
  /** tagName của phần tử đang focus, nếu có */
  targetTag?: string;
  isContentEditable?: boolean;
}

const TYPING_TAGS = new Set(["INPUT", "TEXTAREA", "SELECT"]);

export function shortcutAction(e: KeyInfo): ShortcutAction {
  if (e.ctrlKey || e.metaKey || e.altKey) return null; // không chặn Ctrl+F, Cmd+K...
  if (e.key === "Escape") return "close";
  if (TYPING_TAGS.has((e.targetTag ?? "").toUpperCase()) || e.isContentEditable) return null;
  switch (e.key) {
    case "j":
      return "next";
    case "k":
      return "prev";
    case "o":
      return "open"; // Enter không bị chặn: giữ nguyên hành vi mặc định của link/nút
    case "s":
      return "save";
    case "/":
      return "search";
    case "q":
      return "quant"; // đi tới mục Quant từ mọi trang
    case "?":
      return "help";
    default:
      return null;
  }
}

/** Chỉ số kế tiếp, kẹp trong [0, n-1]; chưa chọn mục nào (-1) thì j chọn mục đầu và k chọn mục cuối. */
export function nextIndex(current: number, action: "next" | "prev", n: number): number {
  if (n <= 0) return -1;
  if (current < 0) return action === "next" ? 0 : n - 1;
  return Math.min(n - 1, Math.max(0, current + (action === "next" ? 1 : -1)));
}

export const SHORTCUT_HELP: { keys: string; text: string }[] = [
  { keys: "j / k", text: "Mục kế tiếp / trước đó" },
  { keys: "o", text: "Mở bài gốc (và đánh dấu đã đọc)" },
  { keys: "s", text: "Lưu hoặc bỏ lưu mục đang chọn" },
  { keys: "/", text: "Đi tới trang tìm kiếm" },
  { keys: "q", text: "Đi tới mục Quant" },
  { keys: "?", text: "Hiện/ẩn bảng phím tắt" },
  { keys: "Esc", text: "Đóng bảng phím tắt" },
];
