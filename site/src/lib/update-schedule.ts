// Lịch cập nhật tin: workflow `daily` chạy lúc 07:07 giờ Việt Nam (cron `7 0 * * *` UTC) mỗi ngày.
// Phải khớp .github/workflows/daily.yml (có test). GitHub có thể trễ vài phút nên giao diện nói "khoảng 7h sáng".
import { addDays } from "./sm2.ts";

export const UPDATE_HOUR_VN = 7;
export const UPDATE_MINUTE_VN = 7;
export const UPDATE_CRON_UTC = "7 0 * * *";
export const UPDATE_TEXT = "Tin được tự động cập nhật thêm mỗi ngày lúc 7h sáng (giờ Việt Nam, có thể trễ vài phút).";

const VN_OFFSET_MS = 7 * 3_600_000;

/** Lần cập nhật kế tiếp tính từ `now`: ngày (YYYY-MM-DD, giờ VN) và giờ phút. Đúng 07:07 trở đi thì tính sang ngày mai. */
export function nextUpdate(now: Date = new Date()): { date: string; time: string } {
  const vn = new Date(now.getTime() + VN_OFFSET_MS);
  const today = vn.toISOString().slice(0, 10);
  const minutes = vn.getUTCHours() * 60 + vn.getUTCMinutes();
  const slot = UPDATE_HOUR_VN * 60 + UPDATE_MINUTE_VN;
  return {
    date: minutes < slot ? today : addDays(today, 1),
    time: `${String(UPDATE_HOUR_VN).padStart(2, "0")}:${String(UPDATE_MINUTE_VN).padStart(2, "0")}`,
  };
}

/** "07:07 ngày 04/12/2026" */
export function formatNextUpdate(now: Date = new Date()): string {
  const n = nextUpdate(now);
  return `${n.time} ngày ${n.date.split("-").reverse().join("/")}`;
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
