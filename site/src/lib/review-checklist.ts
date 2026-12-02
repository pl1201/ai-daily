// Tiêu chí duyệt từng loại nội dung nháp (ADR-0008, flows 4.12) và lệnh `make approve`.
// Trang chỉ ghi lại bạn đã kiểm gì; CHỈ lệnh do bạn tự chạy mới đổi `draft` thành `reviewed`.
export type Kind = "lesson" | "problem" | "alpha";

export interface Criterion {
  id: string;
  text: string;
}

export const CRITERIA: Record<Kind, Criterion[]> = {
  lesson: [
    { id: "read", text: "Đã đọc hết bài, không có chỗ vô lý hay quá cơ bản" },
    { id: "sources", text: "Đã mở các nguồn và đối chiếu những khẳng định quan trọng" },
    { id: "code", text: "Đã chạy mã (make lessons-run) và kết quả khớp phần \"Kết quả khi chạy\"" },
    { id: "quiz", text: "Quiz: đáp án đúng duy nhất, phần giải thích khớp bài" },
  ],
  problem: [
    { id: "solve", text: "Tự giải lại đề, không nhìn lời giải, ra cùng đáp án" },
    { id: "steps", text: "Từng bước lời giải đúng (mô phỏng chỉ kiểm đáp án số)" },
    { id: "hint", text: "Gợi ý dẫn đúng hướng và không lộ đáp án" },
    { id: "original", text: "Đề không giống một đề sách quen thuộc" },
  ],
  alpha: [
    { id: "idea", text: "Ý tưởng kinh tế hợp lý và được nói thận trọng (giả thuyết, không bảo đảm)" },
    { id: "explain", text: "Phần giải nghĩa đúng với biểu thức và các toán tử" },
    { id: "brain", text: "Đã tự đối chiếu cú pháp BRAIN và ghi vào ô Ghi chú BRAIN" },
  ],
};

export const KIND_LABEL: Record<Kind, string> = { lesson: "Bài học", problem: "Bài xác suất", alpha: "Alpha" };

export const refOf = (kind: Kind, name: string) => `${kind}:${name}`;

export function isReady(kind: Kind, ticked: string[] | undefined): boolean {
  const have = new Set(ticked ?? []);
  return CRITERIA[kind].every((c) => have.has(c.id));
}

/** Lệnh để bạn tự chạy. Rỗng khi chưa có mục nào đủ tiêu chí. Tên mục chỉ gồm ký tự an toàn (đã lint ở phía Python). */
export function approveCommand(refs: string[]): string {
  const safe = refs.filter((r) => /^(lesson|problem|alpha):[a-z0-9]+(?:-[a-z0-9]+)*(?:\/[a-z0-9]+(?:-[a-z0-9]+)*)?$/.test(r));
  return safe.length ? `make approve ARGS="${safe.join(" ")}"` : "";
}
