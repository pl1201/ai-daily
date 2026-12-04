// Buổi học tối dẫn đường (ADR-0008, flows 4.11). Thuần hàm: nhận lộ trình, trạng thái, ngày và danh sách bài; trả các bước.
import { currentPhase, nextMilestone, planState, todayTasks, weekdayKey, type Plan, type WeekdayKey } from "./quant-plan.ts";
import { daysSinceExport, dueProblems, isTicked, type QuantState } from "./quant-state.ts";

export interface ProblemRef {
  slug: string;
  title: string;
  topic: string;
}
export interface Step {
  id: string;
  title: string;
  detail: string;
  href: string | null;
  auto: boolean; // true: tự nhận biết xong từ dữ liệu; false: bạn tự tick
  done: boolean;
  optional: boolean;
}
export interface Session {
  state: "before" | "active" | "after";
  weekday: WeekdayKey;
  focus: string;
  minutes: number;
  phase: string | null;
  milestone: { title: string; date: string } | null;
  steps: Step[];
}

export const sessionGroup = (today: string) => `session:${today}`;

function attemptsOn(state: QuantState, today: string) {
  return Object.entries(state.problems).flatMap(([slug, list]) => list.filter((a) => a.date === today).map((a) => ({ slug, ...a })));
}

export function buildSession(o: {
  plan: Plan;
  state: QuantState;
  today: string;
  base: string;
  problems: ProblemRef[];
  podSlug: string | null;
  /** Gói Đào sâu đang học (ADR-0009): thêm bước tùy chọn 45 phút; `done` khi đã ghi nhật ký đào sâu hôm nay. */
  deep?: { title: string; href: string; done: boolean } | null;
}): Session {
  const { plan, state, today, base, problems, podSlug } = o;
  const wk = weekdayKey(today);
  const st = planState(plan, today);
  const tasks = todayTasks(plan, today);
  const manual = (id: string) => isTicked(state, sessionGroup(today), id);
  const known = new Set(problems.map((p) => p.slug));
  const due = dueProblems(state, today).filter((s) => known.has(s));
  const todayAttempts = attemptsOn(state, today);
  const doneSlugs = new Set(todayAttempts.map((a) => a.slug));
  const topicOf = (slug: string) => problems.find((p) => p.slug === slug)?.topic;
  const title = (slug: string) => problems.find((p) => p.slug === slug)?.title ?? slug;
  const undone = (filter: (p: ProblemRef) => boolean = () => true) =>
    problems.find((p) => filter(p) && !(state.problems[p.slug]?.length) && p.slug !== podSlug);
  const url = (path: string) => `${base}${path}`;
  const steps: Step[] = [];
  const add = (s: Omit<Step, "optional"> & { optional?: boolean }) => steps.push({ optional: false, ...s });
  const journalToday = state.journal.some((e) => e.date === today);

  // Bài đến hạn ôn luôn đứng đầu: ôn trước khi học mới.
  add({
    id: "review-due",
    title: due.length ? `Ôn ${due.length} bài đến hạn` : "Ôn bài đến hạn",
    detail: due.length ? `Bắt đầu với "${title(due[0])}". Bài làm lại đúng sẽ được dời hạn.` : "Hôm nay không có bài nào đến hạn.",
    href: due.length ? url(`/quant/problem/${due[0]}`) : null,
    auto: true,
    done: due.length === 0 || due.every((s) => doneSlugs.has(s)),
  });

  const probabilityDay = wk === "mon" || wk === "wed" || st !== "active";
  if (probabilityDay && podSlug) {
    add({ id: "problem-of-day", title: `Bài xác suất của ngày: ${title(podSlug)}`, detail: "Bấm giờ, thử trước khi xem gợi ý, rồi tự chấm.", href: url(`/quant/problem/${podSlug}`), auto: true, done: doneSlugs.has(podSlug) });
  }
  if (probabilityDay) {
    const next = undone();
    if (next) add({ id: "extra-problem", title: `Làm thêm một bài chưa làm: ${next.title}`, detail: "Ưu tiên bài chưa từng thử để mở rộng vốn dạng bài.", href: url(`/quant/problem/${next.slug}`), auto: true, done: doneSlugs.size >= 2 });
  }
  if (wk === "wed") {
    const stat = undone((p) => p.topic === "statistics");
    add({ id: "stats-problem", title: stat ? `Một bài thống kê: ${stat.title}` : "Một bài thống kê", detail: "Thứ Tư: ước lượng, kiểm định, hồi quy.", href: stat ? url(`/quant/problem/${stat.slug}`) : url("/quant/problem"), auto: true, done: todayAttempts.some((a) => topicOf(a.slug) === "statistics") });
  }
  if (wk === "mon" && st === "active") {
    add({ id: "mock", title: "Thi thử 45 phút (nếu còn thời gian)", detail: "10 câu chọn theo trọng số, ưu tiên bài từng sai.", href: url("/quant/mock"), auto: true, done: state.mocks.some((m) => m.date === today), optional: true });
  }
  if (wk === "tue" || wk === "thu") {
    add({ id: "pick-idea", title: "Chọn một ý tưởng kinh tế", detail: "Đọc thư viện alpha, viết ra giả thuyết trước khi gõ biểu thức.", href: url("/quant/alpha"), auto: false, done: manual("pick-idea") });
    add({ id: "journal", title: "Ghi ít nhất một mục vào nhật ký alpha", detail: "Nhớ quy tắc tối đa 3 biến thể mỗi ý tưởng.", href: url("/quant/journal"), auto: true, done: journalToday });
  }
  if (wk === "fri") {
    add({ id: "read-finance", title: "Đọc một bài Tài chính định lượng", detail: "Luật cơ bản, alpha decay, turnover.", href: url("/lesson/quant-finance/luat-co-ban-va-alpha-decay"), auto: false, done: manual("read-finance") });
    add({ id: "read-news", title: "Đọc tin Quant của tuần", detail: "Mục Quant trên trang Hôm nay.", href: url("/#quant"), auto: false, done: manual("read-news") });
    add({ id: "unknowns", title: "Ghi lại điều chưa hiểu", detail: "Để hỏi hoặc tra cứu cuối tuần.", href: null, auto: false, done: manual("unknowns") });
  }
  if (wk === "sat") {
    add({ id: "brain-2h", title: "Phiên BRAIN 2 giờ", detail: "Làm liền 2 giờ, nghỉ ngắn khi cần.", href: null, auto: false, done: manual("brain-2h") });
    add({ id: "journal", title: "Ghi nhật ký alpha ngay sau phiên", detail: "Ghi khi còn nhớ lý do qua/trượt.", href: url("/quant/journal"), auto: true, done: journalToday });
  }
  if (wk === "sun") {
    add({ id: "reread", title: "Đọc lại nhật ký alpha của tuần", detail: "Tìm mẫu chung của alpha trượt.", href: url("/quant/journal"), auto: false, done: manual("reread") });
    add({ id: "backup", title: "Xuất JSON sao lưu", detail: "Hoặc đồng bộ qua Gist ở Cài đặt.", href: url("/quant"), auto: true, done: daysSinceExport(state, today) === 0 });
    add({ id: "checklist", title: "Tick checklist tháng", detail: "Mở trang Quant, mục Checklist tháng.", href: url("/quant"), auto: false, done: manual("checklist"), optional: true });
  }
  if (o.deep) {
    add({ id: "deep", title: `Đào sâu 45 phút: ${o.deep.title}`, detail: "Một bậc câu hỏi, một đoạn mã, hoặc một đoạn bài viết; nhớ ghi nhật ký.", href: o.deep.href, auto: true, done: o.deep.done, optional: true });
  }
  const nm = nextMilestone(plan, today);
  const ph = currentPhase(plan, today);
  return {
    state: st,
    weekday: wk,
    focus: tasks?.focus ?? (st === "before" ? "Chưa bắt đầu" : "Đã kết thúc"),
    minutes: tasks?.minutes ?? 60,
    phase: ph?.name ?? null,
    milestone: nm?.date ? { title: nm.title, date: nm.date } : null,
    steps,
  };
}

export function progress(steps: Step[]): { done: number; total: number } {
  const required = steps.filter((s) => !s.optional);
  return { done: required.filter((s) => s.done).length, total: required.length };
}

export function summary(state: QuantState, today: string) {
  const a = attemptsOn(state, today);
  return {
    attempts: a.length,
    correct: a.filter((x) => x.correct).length,
    journal: state.journal.filter((e) => e.date === today).length,
    passed: state.journal.filter((e) => e.date === today && e.passed).length,
  };
}
