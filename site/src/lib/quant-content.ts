// Truy cập bài xác suất lúc build (Node + Astro). Quy tắc nội dung được kiểm ở crawler/quant_problems.py.
import { existsSync, readFileSync } from "node:fs";
import { resolve } from "node:path";
import { getCollection, type CollectionEntry } from "astro:content";
import { parse } from "yaml";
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

// ---- Thư viện alpha ----
export type Alpha = CollectionEntry<"alphas">;
const alphaDir = resolve(process.env.QUANT_ALPHAS ?? "../quant/alphas");

export async function getAlphas(): Promise<Alpha[]> {
  return (await getCollection("alphas")).sort((a, b) => a.data.family.localeCompare(b.data.family) || a.id.localeCompare(b.id));
}

export interface Stats {
  sharpe: number;
  turnover: number;
  ic: number;
}
export interface Fingerprints {
  seed: number;
  shape: [number, number];
  alphas: Record<string, { null: Stats; planted: Stats }>;
  correlation: Record<string, Record<string, number>>;
}
export function loadFingerprints(): Fingerprints | null {
  const file = resolve(alphaDir, "_fingerprints.json");
  return existsSync(file) ? (JSON.parse(readFileSync(file, "utf-8")) as Fingerprints) : null;
}

export interface OperatorDoc {
  name: string;
  signature: string;
  meaning: string;
  example?: string;
}
export function loadOperators(): { operators: OperatorDoc[]; inputs: { name: string; meaning: string }[] } {
  return parse(readFileSync(resolve(alphaDir, "operators.yaml"), "utf-8"));
}

/** Toán tử xuất hiện trong biểu thức, theo thứ tự lần đầu gặp. */
export function operatorsIn(expression: string, known: Set<string>): string[] {
  const out: string[] = [];
  for (const m of expression.matchAll(/([a-z_]+)\s*\(/g)) if (known.has(m[1]) && !out.includes(m[1])) out.push(m[1]);
  return out;
}

export function inputsIn(expression: string, known: Set<string>): string[] {
  const out: string[] = [];
  for (const m of expression.matchAll(/[a-z_]+/g)) if (known.has(m[0]) && !out.includes(m[0])) out.push(m[0]);
  return out;
}
