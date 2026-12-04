import { expect, test } from "@playwright/test";
import { readFileSync } from "node:fs";

// Mục Đào sâu (ADR-0009).
test.describe("Đào sâu", () => {
  test("danh sách có gói AI/ML và Quant, lọc theo lĩnh vực, có paper gần đây", async ({ page }) => {
    await page.goto("dao-sau");
    await expect(page.getByRole("heading", { level: 1, name: "Đào sâu" })).toBeVisible();
    const packs = page.locator("#pack-list li");
    expect(await packs.count()).toBeGreaterThanOrEqual(2);
    await page.getByRole("button", { name: "Quant" }).click();
    const visible = await packs.evaluateAll((els) => els.filter((e) => !(e as HTMLElement).hidden).map((e) => (e as HTMLElement).dataset.domain));
    expect(visible.length).toBeGreaterThan(0);
    expect(visible.every((d) => d === "quant")).toBe(true);
    expect(await page.locator("#paper-list a").count()).toBeGreaterThan(0);
  });

  test("trang gói: paper đã kiểm chứng, 5 bậc với prompt sao chép, link mã ghim commit, lời giải mẫu", async ({ page }) => {
    await page.goto("dao-sau/linear-attention-delta-rule");
    await expect(page.locator("h1")).toContainText("Linear attention");
    await expect(page.getByRole("link", { name: /Parallelizing Linear Transformers/ }).first()).toHaveAttribute("href", "https://arxiv.org/abs/2406.06484");
    await expect(page.locator("#ladder li")).toHaveCount(5);
    await expect(page.locator("#stages li")).toHaveCount(5);
    const codeLinks = await page.locator(".code-ref h3 a").evaluateAll((els) => els.map((e) => (e as HTMLAnchorElement).href));
    expect(codeLinks.every((u) => /\/blob\/[0-9a-f]{40}\//.test(u))).toBe(true);
    await page.locator('#ladder li[data-level="1"] summary').click();
    const prompt = await page.locator('#ladder li[data-level="1"] pre.prompt').textContent();
    expect(prompt).toContain("https://arxiv.org/abs/2406.06484");
    expect(prompt).toContain("Đừng đưa đáp án ngay");
    await page.locator(".sim summary").click();
    await expect(page.locator(".sim pre")).toContainText("def delta_rule_chunkwise");
    await expect(page.locator(".draft").first()).toHaveText("Bản nháp");
  });

  test("bắt đầu gói, tick bậc và chặng, ghi nhật ký có chỗ AI sai, lưu qua tải lại; chỉ dùng khóa riêng", async ({ page }) => {
    await page.goto("dao-sau/turnover-adjusted-ir");
    await page.getByRole("button", { name: "Bắt đầu gói này" }).click();
    await expect(page.locator("#deep-status")).toContainText("là gói đang học");
    await page.locator('#ladder li[data-level="1"] input[type="checkbox"]').check();
    await page.locator('#stages li[data-stage="0"] input').check();
    await page.locator('#journal-form textarea[name="ai_wrong"]').fill("Gia sư nói turnover chia 4, mã chia 2");
    await page.locator('#journal-form input[name="minutes"]').fill("40");
    await page.getByRole("button", { name: "Ghi nhật ký" }).click();
    await expect(page.locator("#journal-list")).toContainText("Gia sư AI sai");
    await page.reload();
    await expect(page.locator('#ladder li[data-level="1"] input[type="checkbox"]')).toBeChecked();
    await expect(page.locator("#deep-status")).toContainText("20%");
    const keys = await page.evaluate(() => Object.keys(localStorage));
    expect(keys).toEqual(["ai-daily:deep:v1"]);
    await page.goto("dao-sau");
    await expect(page.locator("#active-card")).toBeVisible();
    await expect(page.locator("#deep-stats")).toContainText("1 lần bắt được gia sư AI sai");
  });

  test("khung bài, rubric và xuất .md", async ({ page }) => {
    await page.goto("dao-sau/linear-attention-delta-rule");
    await page.getByRole("button", { name: "Dùng khung bài" }).click();
    await expect(page.locator("#writeup")).toHaveValue(/## 5\. Thí nghiệm nhỏ của tôi/);
    expect(await page.locator("#rubric input").count()).toBe(6);
    const [dl] = await Promise.all([page.waitForEvent("download"), page.getByRole("button", { name: "Xuất .md" }).click()]);
    expect(dl.suggestedFilename()).toMatch(/^\d{4}-\d{2}-\d{2}-linear-attention.*\.md$/);
    expect(readFileSync((await dl.path())!, "utf-8")).toContain("arxiv.org/abs/2406.06484");
  });

  test("Đào sâu paper này: từ thẻ paper trên Hôm nay sang gói tự tạo; id lạ thì báo không tìm thấy", async ({ page }) => {
    await page.goto("");
    const link = page.locator("#papers a.deep-link").first();
    await expect(link).toBeVisible();
    const title = await page.locator("#papers [data-item]").first().getAttribute("data-title");
    await link.click();
    await expect(page).toHaveURL(/dao-sau\/tu-paper\?id=/);
    await expect(page.locator("#cp-title")).toHaveText(title!);
    await expect(page.locator("#ladder li")).toHaveCount(5);
    await expect(page.locator(".notice")).toContainText("không dùng AI để sinh nội dung");
    await page.goto("dao-sau/tu-paper?id=khongco");
    await expect(page.locator("#not-found")).toBeVisible();
  });

  test("buổi học tối có bước Đào sâu khi đang học một gói", async ({ page }) => {
    await page.goto("dao-sau/linear-attention-delta-rule");
    await page.getByRole("button", { name: "Bắt đầu gói này" }).click();
    await page.goto("quant/session");
    await expect(page.locator('[data-step="deep"]')).toContainText("Đào sâu 45 phút");
  });

  test("không tràn ngang trên điện thoại", async ({ page }) => {
    for (const path of ["dao-sau", "dao-sau/linear-attention-delta-rule", "dao-sau/turnover-adjusted-ir"]) {
      await page.goto(path);
      expect(await page.evaluate(() => document.documentElement.scrollWidth - window.innerWidth), path).toBeLessThanOrEqual(1);
    }
  });
});
