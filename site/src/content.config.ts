// Bài học và thuật ngữ nằm ở gốc repo (lessons/, glossary/) để đọc được ngay trên GitHub.
// Nguồn sự thật của quy tắc là crawler/lessons.py (make lessons-lint); schema ở đây chỉ để có kiểu cho Astro.
import { defineCollection } from "astro:content";
import { glob } from "astro/loaders";
import { z } from "astro/zod";

const source = z.object({
  title: z.string(),
  url: z.string().url(),
  kind: z.enum(["official", "paper", "other"]),
  published: z.coerce.date().optional(),
  note: z.string().optional(),
});

const lessons = defineCollection({
  loader: glob({ pattern: "*/*.md", base: "../lessons" }),
  schema: z.object({
    title: z.string(),
    track: z.string(),
    order: z.number(),
    level: z.enum(["intermediate", "advanced"]),
    prerequisites: z.array(z.string()),
    est_minutes: z.number(),
    tags: z.array(z.string()),
    sources: z.array(source).min(1),
    quiz: z
      .array(
        z.object({
          q: z.string(),
          options: z.array(z.string()),
          answer: z.number(),
          explain: z.string(),
        }),
      )
      .length(3),
    status: z.enum(["draft", "reviewed"]),
    last_verified: z.coerce.date().nullable().optional(),
  }),
});

const glossary = defineCollection({
  loader: glob({ pattern: "*.md", base: "../glossary" }),
  schema: z.object({
    term: z.string(),
    aliases: z.array(z.string()).default([]),
    definition: z.string(),
    tags: z.array(z.string()),
    sources: z.array(source).min(1),
    related_lessons: z.array(z.string()).default([]),
  }),
});

// Bài xác suất Quant (quant/problems/). Quy tắc đầy đủ do crawler/quant_problems.py kiểm (make verify-problems).
export const TOPICS = [
  "conditional-bayes",
  "indicator-expectation",
  "order-statistics",
  "random-walk",
  "martingale",
  "markov-chain",
  "brainteaser",
  "statistics",
] as const;

const problems = defineCollection({
  loader: glob({ pattern: "[!_]*.md", base: "../quant/problems" }),
  schema: z.object({
    title: z.string(),
    topic: z.enum(TOPICS),
    difficulty: z.number().int().min(1).max(5),
    target_minutes: z.number(),
    answer_value: z.number(),
    answer_expr: z.string(),
    status: z.enum(["draft", "reviewed"]),
    sim_exempt: z.string().optional(),
    similar_to: z.string().optional(),
    last_verified: z.coerce.date().nullable().optional(),
  }),
});

// Thư viện alpha (quant/alphas/, ADR-0007). Quy tắc đầy đủ do crawler/alphas.py kiểm (make alpha-lab).
export const FAMILIES = ["reversal", "momentum", "volatility", "gap-intraday", "volume", "liquidity"] as const;

const alphas = defineCollection({
  loader: glob({ pattern: "[!_]*.md", base: "../quant/alphas" }),
  schema: z.object({
    title: z.string(),
    family: z.enum(FAMILIES),
    expression: z.string(),
    horizon: z.string(),
    data_category: z.string(),
    status: z.enum(["draft", "reviewed"]),
    last_verified: z.coerce.date().nullable().optional(),
    variants: z.array(z.object({ expression: z.string(), note: z.string() })).max(3),
    references: z.array(z.object({ title: z.string(), note: z.string(), url: z.string().url().optional() })),
  }),
});

// Gói Đào sâu (deepdives/, ADR-0009). Quy tắc đầy đủ do crawler/deepdives.py kiểm (make deepdive-lint).
const rung = z.object({ level: z.number().int().min(1).max(5), question: z.string(), done_when: z.string() });
const deepdives = defineCollection({
  loader: glob({ pattern: "[!_]*.md", base: "../deepdives" }),
  schema: z.object({
    title: z.string(),
    domain: z.enum(["ai", "quant"]),
    level: z.enum(["intermediate", "advanced"]),
    weeks: z.number().int(),
    status: z.enum(["draft", "reviewed"]),
    last_verified: z.coerce.date().nullable().optional(),
    outcome: z.string(),
    prerequisites: z.array(z.string()).default([]),
    paper: z.object({ title: z.string(), url: z.string().url(), published: z.coerce.date(), authors: z.string() }),
    related: z.array(source).default([]),
    code: z.array(z.object({ title: z.string(), url: z.string().url(), note: z.string(), questions: z.array(z.string()) })),
    ladder: z.array(rung).length(5),
  }),
});

export const collections = { lessons, glossary, problems, alphas, deepdives };
