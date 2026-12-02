// Đọc quant/plan.yaml lúc build (Node). Mã trình duyệt nhận dữ liệu đã parse qua JSON nhúng trong trang.
import { readFileSync } from "node:fs";
import { resolve } from "node:path";
import { parse } from "yaml";
import type { Plan } from "./quant-plan.ts";

export const PLAN_PATH = resolve(process.env.QUANT_PLAN ?? "../quant/plan.yaml");

export function parsePlan(text: string): Plan {
  const raw = parse(text) as Plan;
  // YAML có thể trả `null` cho mốc chưa có ngày; chuẩn hóa để kiểu luôn đúng.
  raw.milestones = raw.milestones.map((m) => ({ ...m, date: m.date ?? null, targets: m.targets ?? {} }));
  return raw;
}

export function loadPlan(path: string = PLAN_PATH): Plan {
  return parsePlan(readFileSync(path, "utf-8"));
}
