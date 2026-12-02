// Số ngày liên tiếp một nguồn tin lỗi. PHẢI giống crawler/health.py::failure_streaks
// (đối chiếu bằng tests/golden/failure_streaks.json).
export const STREAK_WARN = 3;

/** `days`: trạng thái từng nguồn của mỗi ngày, mới nhất đứng đầu. Chỉ trả nguồn có chuỗi > 0. */
export function failureStreaks(days: Record<string, string>[]): Record<string, number> {
  const out: Record<string, number> = {};
  if (days.length === 0) return out;
  for (const source of Object.keys(days[0])) {
    let n = 0;
    for (const day of days) {
      if (day[source] === "failed") n += 1;
      else break;
    }
    if (n) out[source] = n;
  }
  return out;
}
