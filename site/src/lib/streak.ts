// Streak = số ngày (giờ VN) liên tiếp đã hoàn thành quiz của một bài học.
import { addDays } from "./sm2.ts";

export interface Streak {
  current: number;
  best: number;
  last_day: string | null;
}

export const emptyStreak = (): Streak => ({ current: 0, best: 0, last_day: null });

/** Ghi nhận hoàn thành trong ngày `today`. Làm nhiều lần trong ngày không cộng thêm. */
export function recordCompletion(s: Streak, today: string): Streak {
  if (s.last_day === today) return s;
  const continues = s.last_day === addDays(today, -1);
  const current = continues ? s.current + 1 : 1;
  return { current, best: Math.max(s.best, current), last_day: today };
}

/** Giá trị hiển thị: nếu bỏ lỡ hơn một ngày thì streak đã đứt (hiện 0 dù chưa ghi lại). */
export function displayStreak(s: Streak, today: string): number {
  if (!s.last_day) return 0;
  return s.last_day === today || s.last_day === addDays(today, -1) ? s.current : 0;
}
