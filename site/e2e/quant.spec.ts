import { expect, test, type Page } from "@playwright/test";
import { readFileSync } from "node:fs";

// Mục Quant (docs/quant.md). Dùng đồng hồ cố định để kết quả không đổi theo ngày chạy test.
const WED = new Date("2026-12-02T12:00:00+07:00"); // thứ Tư, giai đoạn "Nền tảng", mốc kế 20/12/2026 (còn 18 ngày)
const SLUG = "tin-hieu-mua-bayes";

async function at(page: Page, when: Date) {
  await page.clock.setFixedTime(when);
}

test.describe("Quant: lộ trình", () => {
  test("hiện việc tối nay, giai đoạn, đếm ngược và tiến độ", async ({ page }) => {
    await at(page, WED);
    await page.goto("quant");
    await expect(page.getByRole("heading", { level: 1, name: "Quant" })).toBeVisible();
    await expect(page.locator("#tonight-focus")).toHaveText("Xác suất và thống kê");
    await expect(page.locator("#tonight-items li").first()).toBeVisible();
    await expect(page.locator("#h-phase")).toHaveText("Nền tảng");
    await expect(page.locator("#countdown")).toHaveText("Còn 18 ngày");
    await expect(page.locator("#countdown-title")).toContainText("20/12/2026");
    await expect(page.locator("#progress")).toContainText("0/60");
    await expect(page.locator("#link-today")).toHaveAttribute("href", /\/quant\/problem\/.+/);
  });

  test("ngày đầu, ngày cuối và ngoài lộ trình", async ({ page }) => {
    await at(page, new Date("2026-11-23T08:00:00+07:00"));
    await page.goto("quant");
    await expect(page.locator("#tonight-focus")).toHaveText("Xác suất và thống kê"); // thứ Hai
    await expect(page.locator("#h-phase")).toHaveText("Nền tảng");

    await at(page, new Date("2027-05-23T08:00:00+07:00"));
    await page.goto("quant");
    await expect(page.locator("#tonight-focus")).toHaveText("Ôn lại tuần"); // Chủ nhật cuối
    await expect(page.locator("#h-phase")).toHaveText("IQC và phỏng vấn");
    await expect(page.locator("#countdown")).toHaveText("Hôm nay"); // đúng ngày nộp đơn

    await at(page, new Date("2026-11-22T08:00:00+07:00"));
    await page.goto("quant");
    await expect(page.locator("#state-note")).toContainText("23/11/2026");
    await expect(page.locator("#tonight-focus")).toHaveText("Chưa bắt đầu");

    await at(page, new Date("2027-06-01T08:00:00+07:00"));
    await page.goto("quant");
    await expect(page.locator("#state-note")).toContainText("kết thúc");
    await expect(page.locator("#countdown")).toHaveText("Đã qua mọi mốc");
  });

  test("phím tắt q đi tới Quant; thanh điều hướng có Quant và không còn Đã lưu", async ({ page, isMobile }) => {
    await page.goto("");
    const names = await page.locator('nav[aria-label="Chính"] a').allTextContents();
    expect(names).toContain("Quant");
    expect(names).not.toContain("Đã lưu");
    await expect(page.locator(".footer-links").getByRole("link", { name: "Đã lưu" })).toBeVisible();
    if (!isMobile) {
      await page.keyboard.press("q");
      await expect(page).toHaveURL(/\/quant$/);
    }
  });

  test("PWA: bài xác suất của ngày được đăng ký để lưu offline", async ({ page }) => {
    await at(page, WED);
    await page.goto("quant");
    const href = await page.locator("#link-today").getAttribute("href");
    const pre = await page.locator("#precache").getAttribute("data-precache");
    expect(pre).toContain(new URL(href!, page.url()).href);
  });

  test("checklist trống hướng dẫn nơi điền", async ({ page }) => {
    await at(page, WED);
    await page.goto("quant");
    await expect(page.locator("#checklist")).toContainText("quant/plan.yaml");
  });
});

test.describe("Quant: bài xác suất", () => {
  test("làm một bài: đồng hồ, gợi ý, lời giải, công thức, tự chấm sai -> vào hàng ôn", async ({ page }) => {
    await at(page, WED);
    await page.goto(`quant/problem/${SLUG}`);
    await expect(page.locator("#clock")).toBeVisible();
    await expect(page.locator('.part[data-part="de"]')).toBeVisible();
    await expect(page.locator('.part[data-part="goi-y"]')).toBeHidden();
    await expect(page.locator('.part[data-part="loi-giai"]')).toBeHidden();
    expect(await page.locator(".katex").count()).toBeGreaterThan(0);
    await expect(page.locator(".draft").first()).toHaveText("Bản nháp");

    await page.getByRole("button", { name: "Hiện gợi ý" }).click();
    await expect(page.locator('.part[data-part="goi-y"]')).toBeVisible();
    await expect(page.locator('.part[data-part="loi-giai"]')).toBeHidden();
    await page.getByRole("button", { name: "Hiện lời giải" }).click();
    await expect(page.locator('.part[data-part="loi-giai"]')).toBeVisible();
    await expect(page.locator("#answer-line")).toContainText("48/83");

    await page.getByRole("button", { name: "Tôi làm sai" }).click();
    await expect(page.locator("#grade-msg")).toContainText("hàng ôn");
    await expect(page.getByRole("button", { name: "Tôi làm đúng" })).toBeDisabled();

    // Thẻ nằm trong khóa Quant, không đụng khóa AI/Ops.
    const keys = await page.evaluate(() => Object.keys(localStorage));
    expect(keys).toContain("ai-daily:quant:v1");
    expect(keys).not.toContain("ai-daily:v1");
    const state = await page.evaluate(() => JSON.parse(localStorage.getItem("ai-daily:quant:v1")!));
    expect(state.cards[`qp:${SLUG}`]).toBeTruthy();
    expect(state.problems[SLUG]).toHaveLength(1);
    expect(state.problems[SLUG][0].correct).toBe(false);

    await page.goto("quant");
    await expect(page.locator("#progress")).toContainText("1/60");
    await expect(page.locator("#due-card")).toBeHidden(); // sai hôm nay thì ôn lại ngày mai
    await page.goto("quant/problem");
    await expect(page.locator(`li[data-slug="${SLUG}"] .mark`)).toHaveText("đang ôn");

    await at(page, new Date("2026-12-03T12:00:00+07:00")); // hôm sau: bài đến hạn ôn
    await page.goto("quant");
    await expect(page.locator("#due-list")).toContainText("Chỉ báo mua");
    await page.goto("quant/problem");
    await expect(page.locator(`li[data-slug="${SLUG}"] .mark`)).toHaveText("đến hạn ôn");
  });

  test("xem mô phỏng: có mã nguồn và kết quả CI", async ({ page }) => {
    await page.goto(`quant/problem/${SLUG}`);
    await page.locator(".sim summary").click();
    await expect(page.locator(".sim pre")).toContainText("def simulate");
    await expect(page.locator(".sim")).toContainText("sai số chuẩn");
  });

  test("kho bài có 60 bài, gom theo chủ đề, và đủ 8 chủ đề", async ({ page }) => {
    await page.goto("quant/problem");
    expect(await page.locator(".problem-list li").count()).toBeGreaterThanOrEqual(60);
    expect(await page.locator("section > h2").count()).toBeGreaterThanOrEqual(8);
  });
});

async function startMock(page: Page) {
  await page.goto("quant/mock");
  await page.getByRole("button", { name: "Bắt đầu đề thi" }).click();
  await expect(page.locator("#exam")).toBeVisible();
}

async function answers(page: Page): Promise<Record<string, number>> {
  const data = JSON.parse((await page.locator("#quant-data").textContent()) ?? "{}") as { metas: { slug: string; answer_value: number }[] };
  return Object.fromEntries(data.metas.map((m) => [m.slug, m.answer_value]));
}

test.describe("Quant: thi thử", () => {
  test("đề 10 câu; đúng hết thì 10/10, lưu vào lịch sử và biểu đồ", async ({ page }) => {
    await at(page, WED);
    await startMock(page);
    await expect(page.locator(".mock-q")).toHaveCount(10);
    await expect(page.locator("#clock")).toHaveText(/^4[45]:\d\d$/);
    const truth = await answers(page);
    for (const input of await page.locator('.mock-q input[type="text"]').all()) {
      const slug = (await input.getAttribute("id"))!.replace("ans-", "");
      await input.fill(String(truth[slug]));
    }
    page.once("dialog", (d) => d.accept());
    await page.getByRole("button", { name: "Nộp bài" }).click();
    await expect(page.locator("#score-line")).toHaveText("Điểm: 10/10");
    await page.getByRole("button", { name: "Lưu kết quả" }).click();
    await expect(page.locator("#save-msg")).toContainText("Đã lưu 10/10");
    await expect(page.locator("#history li").first()).toContainText("10/10");
    await expect(page.locator("#chart svg")).toBeVisible();
    const state = await page.evaluate(() => JSON.parse(localStorage.getItem("ai-daily:quant:v1")!));
    expect(state.mocks).toHaveLength(1);
    expect(Object.keys(state.cards)).toHaveLength(0); // đúng hết thì không có thẻ ôn
  });

  test("để trống thì sai hết; câu sai vào hàng ôn; có thể tick tính là đúng", async ({ page }) => {
    await at(page, WED);
    await startMock(page);
    page.once("dialog", (d) => d.accept());
    await page.getByRole("button", { name: "Nộp bài" }).click();
    await expect(page.locator("#score-line")).toHaveText("Điểm: 0/10");
    await page.locator("#result-list .q-check input").first().check();
    await expect(page.locator("#score-line")).toHaveText("Điểm: 1/10");
    await page.getByRole("button", { name: "Lưu kết quả" }).click();
    const state = await page.evaluate(() => JSON.parse(localStorage.getItem("ai-daily:quant:v1")!));
    expect(Object.keys(state.cards)).toHaveLength(9);
    expect(state.mocks[0].score).toBe(1);
  });

  test("tải lại giữa chừng thì đề và đáp án đã nhập vẫn còn", async ({ page }) => {
    await at(page, WED);
    await startMock(page);
    const first = page.locator('.mock-q input[type="text"]').first();
    await first.fill("0.5");
    const title = await page.locator(".mock-q h3").first().textContent();
    await page.reload();
    await expect(page.locator("#exam")).toBeVisible();
    await expect(page.locator(".mock-q h3").first()).toHaveText(title!);
    await expect(page.locator('.mock-q input[type="text"]').first()).toHaveValue("0.5");
  });
});

async function addEntry(page: Page, idea: string, opts: { passed?: boolean; category?: string; expr?: string } = {}) {
  await page.locator('input[name="idea"]').fill(idea);
  await page.locator('textarea[name="expression"]').fill(opts.expr ?? "-rank(delta(close, 5))");
  await page.locator('input[name="data_category"]').fill(opts.category ?? "price");
  await page.locator('input[name="sharpe"]').fill("1.35");
  await page.locator('input[name="turnover"]').fill("0.3");
  if (opts.passed) await page.locator('input[name="passed"]').check();
  await page.locator('textarea[name="why"]').fill("Sharpe đủ, tương quan thấp");
  await page.getByRole("button", { name: /Ghi vào nhật ký|Vẫn ghi/ }).click();
}

test.describe("Quant: nhật ký alpha", () => {
  test("ghi mục, bắt buộc có ý tưởng, thống kê và dữ liệu chỉ ở khóa Quant", async ({ page }) => {
    await at(page, WED);
    await page.goto("quant/journal");
    await page.getByRole("button", { name: "Ghi vào nhật ký" }).click(); // ô ý tưởng bắt buộc: trình duyệt chặn gửi form
    await expect(page.locator("#entries .j-entry")).toHaveCount(0);

    await addEntry(page, "Đảo chiều ngắn hạn", { passed: true });
    await expect(page.locator("#entries .j-entry")).toHaveCount(1);
    await expect(page.locator("#stats-line")).toContainText("1 alpha đã thử · 1 qua tiêu chí · 1 ý tưởng · 1 nhóm dữ liệu");
    await expect(page.locator(".j-entry")).toContainText("-rank(delta(close, 5))");
    const keys = await page.evaluate(() => Object.keys(localStorage));
    expect(keys).toEqual(["ai-daily:quant:v1"]);
  });

  test("biến thể thứ 4 của cùng một ý tưởng bị cảnh báo và phải xác nhận", async ({ page }) => {
    await at(page, WED);
    await page.goto("quant/journal");
    for (let i = 1; i <= 3; i++) await addEntry(page, "Momentum theo ngành", { expr: `rank(ts_mean(returns, ${i * 5}))` });
    await expect(page.locator("#entries .j-entry")).toHaveCount(3);
    await page.locator('input[name="idea"]').fill("momentum  THEO ngành"); // khác hoa thường/khoảng trắng vẫn là cùng ý tưởng
    await expect(page.locator("#variant-warn")).toBeVisible();
    await expect(page.locator("#variant-warn")).toContainText(/biến thể thứ 4/i);
    await expect(page.locator("#add")).toHaveText("Vẫn ghi biến thể thứ 4");
    await page.locator("#add").click(); // lần bấm đầu: chỉ cảnh báo
    await expect(page.locator("#entries .j-entry")).toHaveCount(3);
    await page.locator("#add").click(); // lần hai: xác nhận ghi
    await expect(page.locator("#entries .j-entry")).toHaveCount(4);
    await page.locator('input[name="idea"]').fill("Ý tưởng khác hẳn");
    await expect(page.locator("#variant-warn")).toBeHidden();
  });

  test("export JSON và CSV, xóa dữ liệu, rồi import lại", async ({ page }) => {
    await at(page, WED);
    await page.goto("quant/journal");
    await addEntry(page, "Giá đảo chiều", { passed: true, expr: '-rank(a, "b")' });
    await addEntry(page, "Dòng tiền thông minh", { passed: false, category: "volume" });

    const [json] = await Promise.all([page.waitForEvent("download"), page.getByRole("button", { name: "Xuất JSON" }).click()]);
    const jsonText = readFileSync((await json.path())!, "utf-8");
    expect(json.suggestedFilename()).toMatch(/^quant-\d{4}-\d{2}-\d{2}\.json$/);
    expect(JSON.parse(jsonText).state.journal).toHaveLength(2);

    const [csv] = await Promise.all([page.waitForEvent("download"), page.getByRole("button", { name: "Xuất CSV" }).click()]);
    const csvText = readFileSync((await csv.path())!, "utf-8");
    expect(csvText.startsWith("﻿date,idea,expression")).toBe(true);
    expect(csvText).toContain("Giá đảo chiều");
    expect(csvText).toContain(",pass,");
    expect(csvText).toContain("\"'-rank(a, \"\"b\"\")\""); // chặn công thức Excel, thoát ngoặc kép

    await page.evaluate(() => localStorage.clear());
    await page.reload();
    await expect(page.locator("#entries .j-entry")).toHaveCount(0);

    await page.setInputFiles("#import", { name: "quant.json", mimeType: "application/json", buffer: Buffer.from(jsonText) });
    await expect(page.locator("#io-msg")).toContainText("Đã nhập: 2 mục");
    await expect(page.locator("#entries .j-entry")).toHaveCount(2);
    await page.reload();
    await expect(page.locator("#entries .j-entry")).toHaveCount(2);

    await page.setInputFiles("#import", { name: "rac.json", mimeType: "application/json", buffer: Buffer.from("không phải json") });
    await expect(page.locator("#io-msg")).toContainText("JSON");
    await expect(page.locator("#entries .j-entry")).toHaveCount(2); // dữ liệu cũ không mất khi nhập lỗi
  });

  test("luyện trình bày chọn một alpha đã qua và đếm ngược 2 phút", async ({ page }) => {
    await at(page, WED);
    await page.goto("quant/journal");
    await page.getByRole("button", { name: "Chọn một alpha" }).click();
    await expect(page.locator("#present-idea")).toContainText("Chưa có alpha nào đã qua");
    await addEntry(page, "Chênh lệch giá theo ngành", { passed: true });
    await page.getByRole("button", { name: "Chọn một alpha" }).click();
    await expect(page.locator("#present-idea")).toContainText("Chênh lệch giá theo ngành");
    await expect(page.locator("#present-clock")).toHaveText(/^0[12]:\d\d$/);
  });

  test("nhắc sao lưu hiện khi có dữ liệu mà chưa từng xuất", async ({ page }) => {
    await at(page, WED);
    await page.goto("quant/journal");
    await expect(page.locator("#backup-note")).toBeHidden();
    await addEntry(page, "Ý tưởng bất kỳ");
    await page.reload();
    await expect(page.locator("#backup-note")).toContainText("chưa từng xuất");
    const [d] = await Promise.all([page.waitForEvent("download"), page.getByRole("button", { name: "Xuất JSON" }).click()]);
    await d.path();
    await expect(page.locator("#backup-note")).toBeHidden();
  });
});

test.describe("Quant: điện thoại và truy cập", () => {
  for (const path of ["quant", "quant/problem", `quant/problem/${SLUG}`, "quant/mock", "quant/journal"]) {
    test(`không tràn ngang: /${path}`, async ({ page }) => {
      await page.goto(path);
      await expect(page.locator("h1").first()).toBeVisible();
      const overflow = await page.evaluate(() => document.documentElement.scrollWidth - window.innerWidth);
      expect(overflow).toBeLessThanOrEqual(1);
    });
  }

  test("nút và ô nhập đủ lớn để chạm (>= 44px)", async ({ page, isMobile }) => {
    test.skip(!isMobile, "chỉ đo trên điện thoại");
    await page.goto("quant/journal");
    for (const sel of ["#add", "#export-json", 'input[name="idea"]']) {
      const box = await page.locator(sel).boundingBox();
      expect(box!.height, sel).toBeGreaterThanOrEqual(43);
    }
  });
});

test.describe("Quant: tin quant và bài học quant", () => {
  test("Hôm nay có mục Quant với tin từ arXiv q-fin và blog (mỗi nguồn tối đa 5 mục)", async ({ page }) => {
    await page.goto("");
    await expect(page.getByRole("heading", { level: 2, name: "Quant" })).toBeVisible();
    const cards = page.locator("#quant [data-item]");
    expect(await cards.count()).toBeGreaterThan(3);
    const badges = (await cards.locator(".badge").allTextContents()).join("|");
    expect(badges).toMatch(/arXiv q-fin/);
    expect(badges).toMatch(/Quantocracy|Quantpedia|QuantInsti/);
    const arxiv = (await cards.locator(".badge", { hasText: "arXiv q-fin" }).count());
    expect(arxiv).toBeLessThanOrEqual(5);
    await expect(page.locator('.jump a[href="#quant"]')).toBeVisible();
  });

  test("/quant hiện tin quant mới và link mở ở tab mới", async ({ page }) => {
    await page.goto("quant");
    const links = page.locator("#quant-news a[target=_blank]");
    expect(await links.count()).toBeGreaterThan(2);
    await expect(links.first()).toHaveAttribute("rel", /noopener/);
  });

  test("5 track bài học quant nằm ở /tracks, tách khỏi 7 track AI/vận hành", async ({ page }) => {
    await page.goto("tracks");
    for (const name of ["Xác suất cho phỏng vấn", "Thống kê cho quant", "Tài chính định lượng", "Alpha trên BRAIN", "Chuẩn bị phỏng vấn"]) {
      await expect(page.getByRole("link", { name })).toBeVisible();
    }
    await expect(page.getByRole("heading", { level: 2, name: /Quant/ })).toBeVisible();
  });

  test("bài học quant render công thức KaTeX và đủ 7 mục", async ({ page }) => {
    await page.goto("lesson/quant-probability/ky-thuat-giai-nhanh");
    expect(await page.locator(".prose .katex").count()).toBeGreaterThan(3);
    expect((await page.locator(".prose h2").allTextContents()).length).toBe(7);
    await expect(page.locator(".draft").first()).toHaveText("Bản nháp");
    const overflow = await page.evaluate(() => document.documentElement.scrollWidth - window.innerWidth);
    expect(overflow).toBeLessThanOrEqual(1);
  });

  test("bài học Alpha trên BRAIN ghi rõ dự án không đọc tài liệu BRAIN", async ({ page }) => {
    await page.goto("lesson/quant-brain/khung-alpha-tren-brain");
    await expect(page.locator(".prose")).toContainText("không đọc");
    await expect(page.locator(".prose")).toContainText("chưa điền");
  });

  test("bài học hằng ngày không bao giờ là bài quant", async ({ page }) => {
    await page.goto("lesson");
    const href = await page.locator("[data-lesson-link]").first().getAttribute("href");
    expect(href).not.toMatch(/quant-/);
  });
});

test.describe("Thư viện alpha", () => {
  test("danh mục: 12 alpha, lọc theo họ, bảng dấu vân tay và tương quan", async ({ page }) => {
    await page.goto("quant/alpha");
    await expect(page.getByRole("heading", { level: 1, name: "Thư viện alpha" })).toBeVisible();
    await expect(page.locator(".notice")).toContainText("không phải thư viện của WorldQuant BRAIN");
    const rows = page.locator("#alpha-table tbody tr");
    expect(await rows.count()).toBeGreaterThanOrEqual(12);
    await page.getByRole("button", { name: "Động lượng" }).click();
    const visible = await rows.evaluateAll((els) => els.filter((e) => !(e as HTMLElement).hidden).length);
    expect(visible).toBe(3);
    await page.getByRole("button", { name: "Tất cả" }).click();
    expect(await rows.evaluateAll((els) => els.filter((e) => !(e as HTMLElement).hidden).length)).toBeGreaterThanOrEqual(12);
    expect(await page.locator("table.heat tbody tr").count()).toBeGreaterThanOrEqual(12);
    await expect(page.locator("#op-rank")).toBeVisible();
  });

  test("trang alpha: biểu thức đánh số, giải nghĩa, bảng toán tử, dấu vân tay, biến thể, tài liệu tham khảo", async ({ page }) => {
    await page.goto("quant/alpha/dao-chieu-5-ngay");
    await expect(page.locator("#expr")).toHaveText("-rank(delta(close, 5) / delay(close, 5))");
    await expect(page.locator("section.abstract")).toContainText("Giả thuyết");
    expect(await page.locator(".prose h2").allTextContents()).toEqual(["Ý tưởng kinh tế", "Giải nghĩa biểu thức", "Khi nào hỏng"]);
    const sigs = await page.locator("td a code").allTextContents();
    for (const op of ["rank(x)", "delta(x, d)", "delay(x, d)"]) expect(sigs).toContain(op);
    await expect(page.getByRole("heading", { name: "Dấu vân tay trên dữ liệu giả" })).toBeVisible();
    await expect(page.locator("ol li code.expr")).toHaveCount(3);
    await expect(page.getByRole("heading", { name: "Tài liệu tham khảo" })).toBeVisible();
    await expect(page.locator(".draft").first()).toHaveText("Bản nháp");
  });

  test("ghi chú BRAIN lưu trong khóa Quant, giữ sau khi tải lại và nằm trong file xuất", async ({ page }) => {
    await page.goto("quant/alpha/dao-chieu-5-ngay");
    await page.locator("#note").fill("BRAIN: ts_delta thay cho delta");
    await expect(page.locator("#note-msg")).toContainText("Đã lưu");
    await page.reload();
    await expect(page.locator("#note")).toHaveValue("BRAIN: ts_delta thay cho delta");
    const keys = await page.evaluate(() => Object.keys(localStorage));
    expect(keys).toEqual(["ai-daily:quant:v1"]);
    const state = await page.evaluate(() => JSON.parse(localStorage.getItem("ai-daily:quant:v1")!));
    expect(state.alpha_notes["dao-chieu-5-ngay"]).toContain("ts_delta");
  });

  test("Ghi vào nhật ký điền sẵn ý tưởng và biểu thức", async ({ page }) => {
    await page.goto("quant/alpha/dong-luong-12-1");
    await page.getByRole("link", { name: "Ghi vào nhật ký alpha" }).click();
    await expect(page).toHaveURL(/quant\/journal\?idea=/);
    await expect(page.locator('input[name="idea"]')).toHaveValue("Động lượng 12-1 tháng");
    await expect(page.locator('textarea[name="expression"]')).toHaveValue("rank(delay(close, 21) / delay(close, 252) - 1)");
    await expect(page.locator("#form-msg")).toContainText("viết lại ý tưởng kinh tế");
  });

  test("không tràn ngang trên điện thoại", async ({ page }) => {
    for (const path of ["quant/alpha", "quant/alpha/gan-dinh-52-tuan"]) {
      await page.goto(path);
      const overflow = await page.evaluate(() => document.documentElement.scrollWidth - window.innerWidth);
      expect(overflow, path).toBeLessThanOrEqual(1);
    }
  });
});

test.describe("Giao diện học thuật", () => {
  test("chữ có chân tự host, bài học có khối Tóm tắt và Tài liệu tham khảo đánh số", async ({ page }) => {
    await page.goto("lesson/inference-optimization/kv-cache-and-paged-attention");
    const font = await page.evaluate(() => getComputedStyle(document.body).fontFamily);
    expect(font).toMatch(/Source Serif 4/);
    await expect(page.locator("section.abstract h2")).toHaveText("Vì sao cần biết");
    await expect(page.locator(".keywords")).toContainText("Từ khóa");
    await expect(page.getByRole("heading", { name: "Tài liệu tham khảo" })).toBeVisible();
    const marker = await page.locator(".reading li").first().evaluate((e) => getComputedStyle(e, "::before").content);
    expect(marker).toContain("counter(ref)"); // số thứ tự [1], [2]... do CSS counter sinh ra
    const h2 = await page.locator(".prose > h2").nth(1).evaluate((e) => getComputedStyle(e, "::before").content);
    expect(h2).toContain("counter(sec)"); // tiêu đề mục được đánh số bằng CSS counter
  });

  test("không gọi tài nguyên bên thứ ba (phông chữ, CDN)", async ({ page }) => {
    const external: string[] = [];
    page.on("request", (r) => {
      const u = new URL(r.url());
      if (u.hostname !== "127.0.0.1" && u.hostname !== "localhost") external.push(r.url());
    });
    for (const p of ["", "quant", "quant/alpha", "lesson/quant-probability/ky-thuat-giai-nhanh"]) await page.goto(p);
    expect(external).toEqual([]);
  });

  test("chế độ tối vẫn đọc được: nền tối, chữ sáng", async ({ page }) => {
    await page.emulateMedia({ colorScheme: "dark" });
    await page.goto("quant/alpha");
    const [bg, fg] = await page.evaluate(() => [getComputedStyle(document.body).backgroundColor, getComputedStyle(document.body).color]);
    const lum = (c: string) => c.match(/\d+/g)!.slice(0, 3).map(Number).reduce((a, b) => a + b, 0);
    expect(lum(bg)).toBeLessThan(lum(fg));
  });
});
