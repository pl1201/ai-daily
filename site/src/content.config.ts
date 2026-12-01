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

export const collections = { lessons, glossary };
