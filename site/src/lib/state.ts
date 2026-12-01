// Trạng thái cá nhân trong localStorage (không backend). Schema: docs/data-schema.md mục 7.
// Mọi thao tác storage nằm trong try/catch: chế độ riêng tư hoặc bị chặn thì vẫn chạy (không lưu).
import { newCard, review, type Card } from "./sm2.ts";
import { emptyStreak, recordCompletion, type Streak } from "./streak.ts";

export const STORAGE_KEY = "ai-daily:v1";
export const STATE_VERSION = 1;

export interface QuizLogEntry {
  date: string;
  correct: number;
  total: number;
}

export interface AppState {
  version: number;
  read: Record<string, string>; // itemId -> ngày đã đọc
  saved: Record<string, { saved_at: string; snapshot: { title: string; url: string; source: string } }>;
  cards: Record<string, Card>; // "quiz:<lesson>:<index>" | "term:<slug>"
  quiz_log: Record<string, QuizLogEntry>;
  streak: Streak;
  settings: { priority_tracks: string[]; theme: "auto" | "light" | "dark" };
}

export const emptyState = (): AppState => ({
  version: STATE_VERSION,
  read: {},
  saved: {},
  cards: {},
  quiz_log: {},
  streak: emptyStreak(),
  settings: { priority_tracks: [], theme: "auto" },
});

/** Chấp nhận dữ liệu thiếu trường hoặc rác: điền mặc định, bỏ phần không hợp lệ. */
export function normalize(raw: unknown): AppState {
  const base = emptyState();
  if (!raw || typeof raw !== "object") return base;
  const r = raw as Record<string, any>;
  const obj = (v: unknown) => (v && typeof v === "object" && !Array.isArray(v) ? (v as Record<string, any>) : {});
  const cards: Record<string, Card> = {};
  for (const [id, c] of Object.entries(obj(r.cards))) {
    if (c && typeof c.due === "string" && typeof c.ease === "number" && typeof c.interval === "number") {
      cards[id] = {
        ease: c.ease,
        interval: c.interval,
        due: c.due,
        reps: Number(c.reps) || 0,
        lapses: Number(c.lapses) || 0,
        state: ["new", "learning", "review", "mastered"].includes(c.state) ? c.state : "learning",
      };
    }
  }
  const s = obj(r.streak);
  const settings = obj(r.settings);
  return {
    version: STATE_VERSION,
    read: obj(r.read),
    saved: obj(r.saved),
    cards,
    quiz_log: obj(r.quiz_log),
    streak: {
      current: Number(s.current) || 0,
      best: Number(s.best) || 0,
      last_day: typeof s.last_day === "string" ? s.last_day : null,
    },
    settings: {
      priority_tracks: Array.isArray(settings.priority_tracks) ? settings.priority_tracks.map(String) : [],
      theme: ["auto", "light", "dark"].includes(settings.theme) ? settings.theme : "auto",
    },
  };
}

export function load(storage: Pick<Storage, "getItem"> | null = safeStorage()): AppState {
  try {
    const text = storage?.getItem(STORAGE_KEY);
    return normalize(text ? JSON.parse(text) : null);
  } catch {
    return emptyState();
  }
}

export function save(state: AppState, storage: Pick<Storage, "setItem"> | null = safeStorage()): boolean {
  try {
    storage?.setItem(STORAGE_KEY, JSON.stringify(state));
    return storage != null;
  } catch {
    return false; // đầy hoặc bị chặn
  }
}

export function safeStorage(): Storage | null {
  try {
    return typeof localStorage === "undefined" ? null : localStorage;
  } catch {
    return null;
  }
}

export function exportJson(state: AppState): string {
  return JSON.stringify({ app: "ai-daily", exported_at: new Date().toISOString(), state }, null, 2);
}

/** Nhận file export hoặc state trần. Ném Error có thông điệp tiếng Việt nếu không đọc được. */
export function importJson(text: string): AppState {
  let parsed: any;
  try {
    parsed = JSON.parse(text);
  } catch {
    throw new Error("File không phải JSON hợp lệ.");
  }
  const candidate = parsed?.app === "ai-daily" ? parsed.state : parsed;
  if (!candidate || typeof candidate !== "object" || typeof candidate.version !== "number") {
    throw new Error("File không phải bản xuất của ứng dụng này.");
  }
  if (candidate.version > STATE_VERSION) {
    throw new Error("File được tạo bởi phiên bản mới hơn; hãy cập nhật trang rồi thử lại.");
  }
  return normalize(candidate);
}

// ---- Thao tác cấp cao (thuần: nhận state, trả state mới) ----

/** Ghi kết quả quiz: câu sai vào hàng ôn tập; hoàn thành thì cộng streak. */
export function recordQuiz(
  state: AppState,
  lesson: string,
  answers: { index: number; correct: boolean }[],
  today: string,
): AppState {
  const cards = { ...state.cards };
  for (const a of answers) {
    const id = `quiz:${lesson}:${a.index}`;
    if (!a.correct) {
      // Sai lại một thẻ đã có thì tính là quên; chưa có thì tạo thẻ mới, đến hạn hôm nay.
      cards[id] = cards[id] ? review(cards[id], 1, today) : newCard(today);
    }
  }
  return {
    ...state,
    cards,
    quiz_log: {
      ...state.quiz_log,
      [lesson]: { date: today, correct: answers.filter((a) => a.correct).length, total: answers.length },
    },
    streak: recordCompletion(state.streak, today),
  };
}

export function gradeCard(state: AppState, cardId: string, q: number, today: string): AppState {
  const card = state.cards[cardId];
  if (!card) return state;
  return { ...state, cards: { ...state.cards, [cardId]: review(card, q, today) } };
}

export function addTermCard(state: AppState, slug: string, today: string): AppState {
  const id = `term:${slug}`;
  return state.cards[id] ? state : { ...state, cards: { ...state.cards, [id]: newCard(today) } };
}
