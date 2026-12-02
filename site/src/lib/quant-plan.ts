// Lộ trình Quant: PHẢI giống crawler/quant.py (đối chiếu bằng tests/golden/quant_plan.json).
// Thuần hàm, không đụng DOM hay node:fs, nên chạy được ở cả trình duyệt lẫn `node --test`.
import { addDays } from "./sm2.ts";

export const WEEKDAYS = ["mon", "tue", "wed", "thu", "fri", "sat", "sun"] as const;
export type WeekdayKey = (typeof WEEKDAYS)[number];

export interface Phase {
  id: string;
  name: string;
  from: string;
  to: string;
  focus: string;
}
export interface Targets {
  probability_problems?: number | null;
  alpha_passed?: number | null;
  data_categories?: number | null;
}
export interface Milestone {
  date: string | null;
  title: string;
  targets: Targets;
}
export interface Weekday {
  focus: string;
  items: string[];
  minutes: number;
}
export interface MockConfig {
  minutes: number;
  questions: number;
  target_score: number;
  target_from: string;
  topic_weights: Record<string, number>;
  wrong_boost: number;
  due_boost: number;
  unseen_boost: number;
}
export interface Plan {
  start: string;
  end: string;
  phases: Phase[];
  milestones: Milestone[];
  mock: MockConfig;
  weekly: Record<WeekdayKey, Weekday>;
  months: { id: string; checklist: string[] }[];
}

export type PlanState = "before" | "active" | "after";

export function daysBetween(a: string, b: string): number {
  const ms = (s: string) => {
    const [y, m, d] = s.split("-").map(Number);
    return Date.UTC(y, m - 1, d);
  };
  return Math.round((ms(b) - ms(a)) / 86_400_000);
}

export function planState(plan: Plan, day: string): PlanState {
  if (day < plan.start) return "before";
  return day > plan.end ? "after" : "active";
}

/** mon..sun theo ngày dương lịch (không phụ thuộc múi giờ máy). */
export function weekdayKey(day: string): WeekdayKey {
  const [y, m, d] = day.split("-").map(Number);
  const js = new Date(Date.UTC(y, m - 1, d)).getUTCDay(); // 0 = CN
  return WEEKDAYS[(js + 6) % 7];
}

export function todayTasks(plan: Plan, day: string): Weekday | null {
  return planState(plan, day) === "active" ? plan.weekly[weekdayKey(day)] : null;
}

export function currentPhase(plan: Plan, day: string): Phase | null {
  if (planState(plan, day) !== "active") return null;
  return plan.phases.find((p) => p.from <= day && day <= p.to) ?? null;
}

export function nextMilestone(plan: Plan, day: string): Milestone | null {
  let best: Milestone | null = null;
  for (const m of plan.milestones) {
    if (m.date != null && m.date >= day && (best === null || m.date < best.date!)) best = m;
  }
  return best;
}

export function snapshot(plan: Plan, day: string) {
  const tasks = todayTasks(plan, day);
  const phase = currentPhase(plan, day);
  const nxt = nextMilestone(plan, day);
  return {
    day,
    state: planState(plan, day),
    weekday: weekdayKey(day),
    focus: tasks?.focus ?? null,
    phase: phase?.id ?? null,
    next_milestone: nxt?.title ?? null,
    next_milestone_date: nxt?.date ?? null,
    days_to_next: nxt?.date ? daysBetween(day, nxt.date) : null,
  };
}

/** Bài xác suất của ngày (xoay vòng theo slug đã sắp). Python: crawler/quant.py::problem_of_day. */
export function problemOfDay(slugs: string[], plan: Plan, day: string): string | null {
  if (slugs.length === 0) return null;
  const ordered = [...slugs].sort();
  const n = daysBetween(plan.start, day);
  return ordered[((n % ordered.length) + ordered.length) % ordered.length];
}

/** Tháng (YYYY-MM) của ngày. */
export const monthOf = (day: string) => day.slice(0, 7);

export function checklistFor(plan: Plan, day: string): { id: string; checklist: string[] } | null {
  return plan.months.find((m) => m.id === monthOf(day)) ?? null;
}

/** Ngày đầu tuần (thứ Hai) của một ngày: khóa gom nhóm theo tuần cho biểu đồ và thống kê. */
export function weekStart(day: string): string {
  const idx = WEEKDAYS.indexOf(weekdayKey(day));
  return addDays(day, -idx);
}

/** Mốc có ngày >= hôm nay (sớm nhất) đặt mục tiêu `key`; hết mốc thì mốc cuối có mục tiêu đó. Dùng cho "đã làm 34/60". */
export function nextTarget(plan: Plan, day: string, key: keyof Targets): { value: number; date: string } | null {
  const withKey = plan.milestones.filter((m) => m.date != null && m.targets?.[key] != null);
  const future = withKey.filter((m) => m.date! >= day).sort((a, b) => a.date!.localeCompare(b.date!));
  const m = future[0] ?? withKey.sort((a, b) => b.date!.localeCompare(a.date!))[0];
  return m ? { value: m.targets[key] as number, date: m.date! } : null;
}
