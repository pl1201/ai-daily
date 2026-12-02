// Truy cập bài xác suất lúc build (Node + Astro). Quy tắc nội dung được kiểm ở crawler/quant_problems.py.
import { existsSync, readFileSync } from "node:fs";
import { resolve } from "node:path";
import { getCollection, type CollectionEntry } from "astro:content";
import type { ProblemMeta } from "./quant-mock.ts";

export type Problem = CollectionEntry<"problems">;
const dir = resolve(process.env.QUANT_PROBLEMS ?? "../quant/problems");

export async function getProblems(): Promise<Problem[]> {
  return (await getCollection("problems")).sort((a, b) => a.id.localeCompare(b.id));
}

export const toMeta = (p: Problem): ProblemMeta => ({
  slug: p.id,
  title: p.data.title,
  topic: p.data.topic,
  difficulty: p.data.difficulty,
  target_minutes: p.data.target_minutes,
  answer_value: p.data.answer_value,
});

export interface SimResult {
  n: number;
  estimate: number;
  se: number;
  z: number;
  answer: number;
  ok: boolean;
}

/** Mã nguồn mô phỏng và kết quả CI đã commit (`make verify-problems --write`). */
export function simInfo(slug: string): { source: string | null; result: SimResult | null } {
  const file = resolve(dir, `${slug}_sim.py`);
  const results = resolve(dir, "_results.json");
  let result: SimResult | null = null;
  if (existsSync(results)) {
    try {
      result = JSON.parse(readFileSync(results, "utf-8")).problems?.[slug] ?? null;
    } catch {
      result = null;
    }
  }
  return { source: existsSync(file) ? readFileSync(file, "utf-8") : null, result };
}
