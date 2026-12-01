// SM-2 đơn giản hóa cho flashcard. Sơ đồ trạng thái: docs/flows.md mục 4.4.
// Thuần hàm, không đụng DOM/localStorage, nên test được bằng `node --test`.

export type CardState = "new" | "learning" | "review" | "mastered";

export interface Card {
  ease: number; // hệ số dễ, khởi tạo 2.5, tối thiểu 1.3
  interval: number; // số ngày tới lần ôn kế tiếp
  due: string; // YYYY-MM-DD (giờ VN)
  reps: number; // số lần trả lời đạt liên tiếp
  lapses: number; // số lần quên
  state: CardState;
}

export const MASTERED_INTERVAL = 21;
export const MIN_EASE = 1.3;

export function newCard(today: string): Card {
  return { ease: 2.5, interval: 0, due: today, reps: 0, lapses: 0, state: "new" };
}

export function addDays(day: string, n: number): string {
  const d = new Date(`${day}T00:00:00Z`);
  d.setUTCDate(d.getUTCDate() + n);
  return d.toISOString().slice(0, 10);
}

/** q: 0-5. < 3 là quên. Trả thẻ mới, không sửa thẻ cũ. */
export function review(card: Card, q: number, today: string): Card {
  if (!Number.isInteger(q) || q < 0 || q > 5) throw new RangeError(`q phải là số nguyên 0-5, nhận ${q}`);

  if (q < 3) {
    // Quên: ôn lại ngày mai, đưa thẻ xuống một bậc, không đổi ease.
    const state: CardState = card.state === "mastered" ? "review" : "learning";
    return { ...card, reps: 0, interval: 1, due: addDays(today, 1), lapses: card.lapses + 1, state };
  }

  const reps = card.reps + 1;
  const interval = reps === 1 ? 1 : reps === 2 ? 6 : Math.round(card.interval * card.ease);
  const ease = Math.max(MIN_EASE, card.ease + 0.1 - (5 - q) * (0.08 + (5 - q) * 0.02));
  let state: CardState;
  if (interval >= MASTERED_INTERVAL) state = "mastered";
  else if (reps >= 2) state = "review";
  else state = "learning";
  return { ease: round2(ease), interval, due: addDays(today, interval), reps, lapses: card.lapses, state };
}

function round2(x: number): number {
  return Math.round(x * 100) / 100;
}

export function isDue(card: Card, today: string): boolean {
  return card.due <= today;
}

export const GRADES = [
  { label: "Quên", q: 1 },
  { label: "Khó", q: 3 },
  { label: "Tốt", q: 4 },
  { label: "Dễ", q: 5 },
] as const;
