// Lịch cập nhật tin: workflow `daily` chạy lúc 07:07 giờ Việt Nam, thử lại 07:37 và 09:17 (lịch GitHub có thể trễ
// hoặc bị bỏ; lượt sau tự bỏ qua nếu đã có dữ liệu). PHẢI khớp .github/workflows/daily.yml (có test).
import { addDays } from "./sm2.ts";

export const UPDATE_HOUR_VN = 7;
export const UPDATE_MINUTE_VN = 7;
/** Các lượt mỗi sáng, giờ VN, tăng dần. Lượt đầu là giờ "chính thức" hiển thị cho người dùng. */
export const UPDATE_SLOTS_VN = ["07:07", "07:37", "09:17"] as const;
/** Cron UTC tương ứng (VN = UTC+7, không có giờ mùa hè). */
export const UPDATE_CRONS_UTC = ["7 0 * * *", "37 0 * * *", "17 2 * * *"] as const;
export const UPDATE_CRON_UTC = UPDATE_CRONS_UTC[0];
export const UPDATE_TEXT = "Tin được tự động cập nhật thêm mỗi ngày lúc 7h sáng (giờ Việt Nam; nếu GitHub hoãn thì thử lại lúc 07:37 và 09:17).";

const VN_OFFSET_MS = 7 * 3_600_000;
const toMin = (hhmm: string) => Number(hhmm.slice(0, 2)) * 60 + Number(hhmm.slice(3, 5));

function vnNow(now: Date): { today: string; minutes: number } {
  const vn = new Date(now.getTime() + VN_OFFSET_MS);
  return { today: vn.toISOString().slice(0, 10), minutes: vn.getUTCHours() * 60 + vn.getUTCMinutes() };
}

/**
 * Lần cập nhật kế tiếp. `lastDay` là ngày (giờ VN) của dữ liệu đang hiển thị.
 * Đã có dữ liệu hôm nay → 07:07 ngày mai. Chưa có → lượt còn lại sớm nhất của sáng nay; hết lượt → 07:07 ngày mai.
 */
export function nextUpdate(now: Date = new Date(), lastDay: string | null = null): { date: string; time: string } {
  const { today, minutes } = vnNow(now);
  if (lastDay !== today) {
    const slot = UPDATE_SLOTS_VN.find((s) => toMin(s) > minutes);
    if (slot) return { date: today, time: slot };
  }
  if (lastDay === today || minutes >= toMin(UPDATE_SLOTS_VN[0])) return { date: addDays(today, 1), time: UPDATE_SLOTS_VN[0] };
  return { date: today, time: UPDATE_SLOTS_VN[0] };
}

/** "07:07 ngày 04/12/2026" */
export function formatNextUpdate(now: Date = new Date(), lastDay: string | null = null): string {
  const n = nextUpdate(now, lastDay);
  return `${n.time} ngày ${n.date.split("-").reverse().join("/")}`;
}

/** Đã qua lượt thứ hai (07:37) mà dữ liệu đang hiển thị chưa phải của hôm nay → nói rõ cho người đọc. */
export function missedTodayMessage(now: Date, lastDay: string | null): string | null {
  const { today, minutes } = vnNow(now);
  if (!lastDay || lastDay >= today || minutes < toMin(UPDATE_SLOTS_VN[1])) return null;
  const d = today.split("-").reverse().join("/");
  return `Bản tin sáng nay (${d}) chưa có: lịch chạy của GitHub có thể bị hoãn. Đang hiện tin ngày ${lastDay.split("-").reverse().join("/")}.`;
}

/** Dữ liệu cũ quá ngưỡng này (giờ) nghĩa là đã lỡ ít nhất một lần cập nhật 07:07. Giống crawler/health.py::STALE_HOURS. */
export const STALE_HOURS = 30;

export function dataAgeHours(generatedAt: string, now: Date = new Date()): number {
  return (now.getTime() - new Date(generatedAt).getTime()) / 3_600_000;
}

export function staleMessage(generatedAt: string, now: Date = new Date()): string | null {
  const h = dataAgeHours(generatedAt, now);
  if (!Number.isFinite(h) || h <= STALE_HOURS) return null;
  const days = Math.floor(h / 24); // dưới 48 giờ vẫn nói bằng giờ cho rõ
  return `Tin trên trang này đã ${h >= 48 ? `${days} ngày` : `${Math.floor(h)} giờ`} tuổi: lần cập nhật gần đây có thể đã không chạy. Xem trang Trạng thái hoặc chạy "make health".`;
}
