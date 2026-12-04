import { expect, test, type Page } from "@playwright/test";
import { readFileSync } from "node:fs";

const LESSON = "lesson/inference-optimization/kv-cache-and-paged-attention";

/** Đọc đáp án đúng nhúng trong trang quiz, trả về chỉ số đáp án SAI và ĐÚNG của từng câu. */
async function quizAnswers(page: Page) {
  const data = JSON.parse((await page.locator("#quiz-data").textContent()) ?? "[]") as { answer: number }[];
  return data.map((d) => ({ right: d.answer, wrong: (d.answer + 1) % 3 }));
}

async function answerAll(page: Page, pick: "right" | "wrong") {
  const answers = await quizAnswers(page);
  for (const [i, a] of answers.entries()) {
    await page.locator(`input[name="q${i}"][value="${a[pick]}"]`).check();
  }
  await page.getByRole("button", { name: "Kiểm tra" }).click();
}

test.describe("Hôm nay", () => {
  test("hiện tin theo mục, bài học của ngày và nhãn bản nháp", async ({ page }) => {
    await page.goto("");
    await expect(page.getByRole("heading", { level: 1, name: "Hôm nay" })).toBeVisible();
    for (const name of ["Tin dev", "Tin AI", "Repo mới", "Paper mới"]) {
      await expect(page.getByRole("heading", { level: 2, name })).toBeVisible();
    }
    expect(await page.locator("[data-item]").count()).toBeGreaterThan(10);
    await expect(page.locator(".lesson-card .draft").first()).toHaveText("Bản nháp");
    await expect(page.locator('a[data-item-link]').first()).toHaveAttribute("rel", /noopener/);
  });

  test("trang chủ và /today cùng nội dung; đường dẫn ngắn hoạt động", async ({ page }) => {
    for (const path of ["today", "lesson", "review", "saved", "archive", "tracks", "glossary", "start", "settings", "status", "search"]) {
      const res = await page.goto(path);
      expect(res?.status(), path).toBe(200);
      await expect(page.locator("h1").first()).toBeVisible();
    }
  });
});

test.describe("Học: bài, quiz, ôn tập, streak", () => {
  test("bài học có đủ 7 mục, Tài liệu tham khảo sắp paper mới nhất trước, sơ đồ vẽ được", async ({ page }) => {
    await page.goto(LESSON);
    const headings = await page.locator(".prose h2").allTextContents();
    expect(headings).toEqual([
      "Vì sao cần biết", "Trực giác", "Cơ chế chi tiết", "Ví dụ chạy được",
      "Trong production", "Lỗi hay gặp", "Câu hỏi phỏng vấn thường gặp",
    ]);
    const years = await page.locator(".reading li:has(.kind.paper)").evaluateAll((els) =>
      els.map((e) => (e.querySelector(".muted")?.textContent ?? "").replace(/[^\d-]/g, "")),
    );
    expect(years.length).toBeGreaterThan(1);
    expect([...years].sort().reverse()).toEqual(years);
    await page.locator("pre.mermaid").first().scrollIntoViewIfNeeded(); // sơ đồ chỉ được vẽ khi gần vào màn hình
    await expect(page.locator("pre.mermaid svg")).toBeVisible({ timeout: 15_000 });
  });

  test("làm sai quiz -> thẻ vào hàng ôn tập -> chấm thẻ -> streak xuất hiện", async ({ page }) => {
    await page.goto(LESSON);
    await answerAll(page, "wrong");
    await expect(page.locator(".result")).toContainText("Kết quả: 0/3");
    await expect(page.locator(".result")).toContainText("vào hàng ôn tập");
    await expect(page.locator(".q.wrong")).toHaveCount(3);

    await page.goto("review");
    await expect(page.locator("#summary")).toContainText("3 thẻ đến hạn");
    await page.getByRole("button", { name: "Hiện đáp án" }).click();
    await page.getByRole("button", { name: "Tốt" }).click();
    await expect(page.locator("#summary")).toContainText("2 thẻ đến hạn");

    await page.goto("");
    await expect(page.locator("[data-streak]")).toContainText("1 ngày");
  });

  test("làm đúng cả 3 câu thì không tạo thẻ ôn tập", async ({ page }) => {
    await page.goto(LESSON);
    await answerAll(page, "right");
    await expect(page.locator(".result")).toContainText("Kết quả: 3/3");
    await page.goto("review");
    await expect(page.locator("#empty")).toContainText("Chưa có thẻ nào");
  });

  test("thanh điều hướng thấy đủ các mục chính trên điện thoại (cuộn ngang được)", async ({ page }) => {
    await page.goto("");
    const names = await page.locator("header nav a").allTextContents();
    expect(names).toEqual(["Hôm nay", "Bài học", "Ôn tập", "Quant", "Đào sâu", "Lộ trình", "Tìm"]);
  });

  test("thiếu câu trả lời thì không chấm", async ({ page }) => {
    await page.goto(LESSON);
    await page.getByRole("button", { name: "Kiểm tra" }).click();
    await expect(page.locator(".result")).toContainText("trả lời đủ 3 câu");
  });

  test("lộ trình và thuật ngữ: link nội bộ đúng base", async ({ page }) => {
    await page.goto("tracks/inference-optimization");
    await expect(page.locator(".track-list li")).toHaveCount(5);
    await page.goto("glossary/kv-cache");
    await expect(page.getByRole("button", { name: "Thêm vào hàng ôn tập" })).toBeVisible();
    await page.getByRole("button", { name: "Thêm vào hàng ôn tập" }).click();
    await page.goto("review");
    await expect(page.locator("#summary")).toContainText("1 thẻ đến hạn");
  });
});

test.describe("Lưu, đã đọc, xuất/nhập", () => {
  test("lưu một tin, giữ sau khi tải lại, hiện ở /saved", async ({ page }) => {
    await page.goto("");
    const card = page.locator("[data-item]").first();
    const title = (await card.getAttribute("data-title")) ?? "";
    await card.getByRole("button", { name: "Lưu" }).click();
    await expect(card.getByRole("button", { name: "Lưu" })).toHaveAttribute("aria-pressed", "true");
    await page.reload();
    await expect(page.locator("[data-item]").first().getByRole("button", { name: "Lưu" })).toHaveAttribute("aria-pressed", "true");
    await page.goto("saved");
    await expect(page.locator("#saved-list")).toContainText(title);
    await page.getByRole("button", { name: "Bỏ lưu" }).click();
    await expect(page.locator("#saved-count")).toContainText("Chưa lưu");
  });

  test("đánh dấu đã đọc làm mờ thẻ", async ({ page }) => {
    await page.goto("");
    const card = page.locator("[data-item]").first();
    await card.getByRole("button", { name: "Đã đọc" }).click();
    await expect(card).toHaveClass(/is-read/);
  });

  test("xuất JSON rồi xóa rồi nhập lại khôi phục đúng trạng thái", async ({ page }, info) => {
    await page.goto("");
    await page.locator("[data-item]").first().getByRole("button", { name: "Lưu" }).click();
    await page.locator("[data-item]").nth(1).getByRole("button", { name: "Đã đọc" }).click();

    await page.goto("settings");
    await expect(page.locator("#stats")).toContainText("1 mục đã lưu");
    const [download] = await Promise.all([page.waitForEvent("download"), page.getByRole("button", { name: "Xuất JSON" }).click()]);
    const file = info.outputPath("backup.json");
    await download.saveAs(file);
    const exported = JSON.parse(readFileSync(file, "utf-8"));
    expect(exported.app).toBe("ai-daily");
    expect(Object.keys(exported.state.saved)).toHaveLength(1);

    page.once("dialog", (d) => d.accept());
    await page.getByRole("button", { name: "Xóa tất cả" }).click();
    await expect(page.locator("#stats")).toContainText("0 mục đã lưu");

    await page.locator("#import").setInputFiles(file);
    await expect(page.locator("#msg")).toContainText("Đã nhập");
    await expect(page.locator("#stats")).toContainText("1 mục đã lưu");
  });

  test("nhập tệp rác báo lỗi tiếng Việt, không làm mất dữ liệu", async ({ page }, info) => {
    await page.goto("");
    await page.locator("[data-item]").first().getByRole("button", { name: "Lưu" }).click();
    await page.goto("settings");
    const bad = info.outputPath("bad.json");
    (await import("node:fs")).writeFileSync(bad, "{không phải json");
    await page.locator("#import").setInputFiles(bad);
    await expect(page.locator("#msg")).toContainText("không phải JSON");
    await expect(page.locator("#stats")).toContainText("1 mục đã lưu");
  });

  test("cài đặt: chọn giao diện tối áp dụng ngay và được nhớ", async ({ page }) => {
    await page.goto("settings");
    await page.locator('input[name="theme"][value="dark"]').check();
    await expect(page.locator("html")).toHaveAttribute("data-theme", "dark");
    await page.goto("");
    await expect(page.locator("html")).toHaveAttribute("data-theme", "dark");
  });
});

test.describe("Phím tắt (máy tính)", () => {
  test.skip(({ isMobile }) => isMobile, "phím tắt dành cho bàn phím");

  test("j/k chuyển mục, s lưu, ? mở bảng, Esc đóng, / sang tìm kiếm", async ({ page }) => {
    await page.goto("");
    await page.keyboard.press("j");
    await expect(page.locator("[data-item].is-current")).toHaveCount(1);
    const first = await page.locator("[data-item].is-current").getAttribute("data-id");
    await page.keyboard.press("j");
    expect(await page.locator("[data-item].is-current").getAttribute("data-id")).not.toBe(first);
    await page.keyboard.press("k");
    expect(await page.locator("[data-item].is-current").getAttribute("data-id")).toBe(first);

    await page.keyboard.press("s");
    await expect(page.locator("[data-item].is-current")).toHaveClass(/is-saved/);

    await page.keyboard.press("?");
    await expect(page.locator("#shortcut-help")).toBeVisible();
    await page.keyboard.press("Escape");
    await expect(page.locator("#shortcut-help")).toBeHidden();

    await page.keyboard.press("/");
    await expect(page).toHaveURL(/\/search\/?$/);
  });

  test("phím tắt không kích hoạt khi đang gõ trong ô nhập", async ({ page }) => {
    await page.goto("search");
    const input = page.locator(".pagefind-ui__search-input");
    await input.waitFor();
    await input.fill("sjk?");
    await expect(page.locator("#shortcut-help")).toHaveCount(0);
  });
});

test.describe("Tìm kiếm, lưu trữ, RSS", () => {
  test("tìm 'speculative decoding' ra bài học tương ứng", async ({ page }) => {
    await page.goto("search");
    await page.locator(".pagefind-ui__search-input").fill("speculative decoding");
    await expect(page.locator(".pagefind-ui__result-link").first()).toBeVisible({ timeout: 15_000 });
    await expect(page.locator(".pagefind-ui__results")).toContainText(/Speculative decoding/i);
  });

  test("tìm bằng tiếng Việt có dấu ra bài học tương ứng", async ({ page }) => {
    await page.goto("search");
    const input = page.locator(".pagefind-ui__search-input");
    await input.fill("lượng tử hóa");
    await expect(page.locator(".pagefind-ui__results")).toContainText(/Lượng tử hóa/, { timeout: 15_000 });
  });

  test("lưu trữ liệt kê các ngày và mở được từng ngày", async ({ page }) => {
    await page.goto("archive");
    const links = page.locator(".archive-list a");
    expect(await links.count()).toBeGreaterThanOrEqual(2);
    await links.first().click();
    await expect(page.getByText("bản lưu trữ")).toBeVisible();
    expect(await page.locator("[data-item]").count()).toBeGreaterThan(5);
  });

  test("RSS là XML hợp lệ, link trỏ về bài gốc", async ({ request }) => {
    const res = await request.get("rss.xml");
    expect(res.status()).toBe(200);
    expect(res.headers()["content-type"]).toContain("xml");
    const xml = await res.text();
    expect(xml.startsWith("<?xml")).toBe(true);
    expect((xml.match(/<item>/g) ?? []).length).toBeGreaterThan(5);
    expect(xml).not.toMatch(/<link>[^<]*pl1201\.github\.io\/ai-daily\/lesson/); // item trỏ ra ngoài, không về site
    expect(xml.match(/<link>https?:\/\/[^<]+<\/link>/g)?.length).toBeGreaterThan(5);
  });
});

test.describe("PWA và offline", () => {
  test("manifest hợp lệ và icon tải được", async ({ page, request }) => {
    await page.goto("");
    const href = await page.locator('link[rel="manifest"]').getAttribute("href");
    const manifest = await (await request.get(href!)).json();
    expect(manifest.display).toBe("standalone");
    expect(manifest.start_url).toBe("/ai-daily/");
    expect(manifest.icons.map((i: { sizes: string }) => i.sizes)).toEqual(expect.arrayContaining(["192x192", "512x512"]));
    expect(manifest.icons.some((i: { purpose?: string }) => i.purpose === "maskable")).toBe(true);
    for (const icon of manifest.icons) expect((await request.get(icon.src)).status()).toBe(200);
  });

  test("mất mạng vẫn mở được trang Hôm nay và bài học của ngày", async ({ page, context }) => {
    await page.goto("");
    await page.evaluate(async () => (await navigator.serviceWorker.ready).active?.state);
    await page.reload(); // lần này trang đã do service worker kiểm soát và được cache
    await expect(page.locator("[data-precache]")).toHaveCount(1);
    const lessonHref = await page.locator("[data-lesson-link]").first().getAttribute("href");
    await page.waitForTimeout(1500); // chờ service worker nạp sẵn bài học của ngày

    await context.setOffline(true);
    await page.goto("");
    await expect(page.getByRole("heading", { level: 1, name: "Hôm nay" })).toBeVisible();
    await expect(page.locator("#offline-banner")).toBeVisible();
    await page.goto(lessonHref!);
    await expect(page.locator("article.lesson h1")).toBeVisible();
    await context.setOffline(false);
  });
});

test.describe("Giao diện điện thoại", () => {
  test("không tràn ngang ở các trang chính", async ({ page }) => {
    for (const path of ["", LESSON, "review", "tracks", "settings", "start"]) {
      await page.goto(path);
      const overflow = await page.evaluate(() => document.documentElement.scrollWidth - document.documentElement.clientWidth);
      expect(overflow, `${path || "/"} tràn ngang ${overflow}px`).toBeLessThanOrEqual(1);
    }
  });

  test("vùng bấm đủ lớn (>= 40px chiều cao) cho nút và điều hướng", async ({ page }) => {
    await page.goto("");
    const small = await page.locator("nav a, button.chip").evaluateAll((els) =>
      els.filter((e) => e.getBoundingClientRect().height < 40).map((e) => e.textContent?.trim()),
    );
    expect(small).toEqual([]);
  });
});

test.describe("Trạng thái cập nhật tin", () => {
  // Dữ liệu mẫu mới nhất là ngày 03/12/2026.
  test("Hôm nay và /status ghi cập nhật mỗi ngày lúc 7h sáng kèm lần kế tiếp", async ({ page }) => {
    await page.clock.setFixedTime(new Date("2026-12-03T10:00:00+07:00"));
    await page.goto("");
    const s = page.locator("#update-status");
    await expect(s).toContainText("cập nhật thêm mỗi ngày lúc 7h sáng");
    await expect(s).toContainText("07:37 và 09:17");
    await expect(page.locator("#next-update")).toHaveText("Lần kế tiếp: 07:07 ngày 04/12/2026.");
    await expect(page.locator("#missed-update")).toBeHidden();
    await page.goto("status");
    await expect(page.locator(".update-status")).toContainText("7h sáng");
    await expect(page.locator(".site-footer")).toContainText("mỗi ngày lúc 7h sáng");
  });

  test("sáng nay chưa có bản tin: lần kế tiếp là lượt còn lại, và ghi rõ đang hiện tin cũ", async ({ page }) => {
    await page.clock.setFixedTime(new Date("2026-12-04T06:30:00+07:00"));
    await page.goto("");
    await expect(page.locator("#next-update")).toContainText("07:07 ngày 04/12/2026");
    await expect(page.locator("#missed-update")).toBeHidden();
    await page.clock.setFixedTime(new Date("2026-12-04T08:00:00+07:00"));
    await page.goto("");
    await expect(page.locator("#next-update")).toContainText("09:17 ngày 04/12/2026");
    await expect(page.locator("#missed-update")).toBeVisible();
    await expect(page.locator("#missed-update")).toContainText("Bản tin sáng nay (04/12/2026) chưa có");
    await page.clock.setFixedTime(new Date("2026-12-04T15:00:00+07:00"));
    await page.goto("status");
    await expect(page.locator("#next-update")).toContainText("07:07 ngày 05/12/2026");
  });

  test("bản lưu trữ không hiện dòng trạng thái cập nhật", async ({ page }) => {
    await page.goto("archive");
    const link = page.locator('.archive-list a').first();
    await link.click();
    await expect(page.locator("#update-status")).toHaveCount(0);
  });
});
