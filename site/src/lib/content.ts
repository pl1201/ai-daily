// Truy cập bài học/thuật ngữ cho các trang. Quy tắc nội dung được kiểm ở crawler/lessons.py.
import { getCollection, type CollectionEntry } from "astro:content";
import { ALL_TRACKS, type LessonRef } from "./schedule.ts";

export type Lesson = CollectionEntry<"lessons">;
export type Term = CollectionEntry<"glossary">;
type Source = Lesson["data"]["sources"][number];

export async function getLessons(): Promise<Lesson[]> {
  const all = await getCollection("lessons");
  const trackIndex = (t: string) => ALL_TRACKS.indexOf(t as (typeof ALL_TRACKS)[number]);
  return all.sort((a, b) => trackIndex(a.data.track) - trackIndex(b.data.track) || a.data.order - b.data.order);
}

export async function getTerms(): Promise<Term[]> {
  return (await getCollection("glossary")).sort((a, b) => a.data.term.localeCompare(b.data.term, "vi"));
}

export const toRef = (l: Lesson): LessonRef => ({ slug: l.id, track: l.data.track, order: l.data.order });

/** "Đọc thêm": tài liệu chính thức trước, rồi nguồn khác, rồi paper mới nhất trước. */
export function readingList(sources: Source[]): Source[] {
  const rank = { official: 0, other: 1, paper: 2 } as const;
  return [...sources].sort(
    (a, b) =>
      rank[a.kind] - rank[b.kind] ||
      (b.published?.getTime() ?? 0) - (a.published?.getTime() ?? 0),
  );
}

export function formatPublished(d?: Date): string {
  return d ? d.toISOString().slice(0, 7) : "";
}

export const baseUrl = (path: string) => `${import.meta.env.BASE_URL.replace(/\/$/, "")}${path}`;
