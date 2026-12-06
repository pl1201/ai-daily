import { expect, test, type BrowserContext, type Page } from "@playwright/test";
import { readFileSync } from "node:fs";

// ADR-0008: đồng bộ Gist mã hóa, buổi học dẫn đường, duyệt nội dung, theo dõi sức khỏe.

// ---------------------------------------------------------------- Gist giả (không bao giờ gọi GitHub thật)
function fakeGitHub() {
  const gists = new Map<string, string>();
  const requests: { method: string; url: string; auth: string | undefined; body?: any }[] = [];
  let n = 0;
  const cors = { "access-control-allow-origin": "*", "access-control-allow-headers": "*", "access-control-allow-methods": "GET,POST,PATCH,OPTIONS" };
  async function install(context: BrowserContext) {
    await context.route("https://api.github.com/**", async (route) => {
      const req = route.request();
      const url = new URL(req.url());
      if (req.method() === "OPTIONS") return route.fulfill({ status: 204, headers: cors });
      const body = req.postData() ? JSON.parse(req.postData()!) : undefined;
      requests.push({ method: req.method(), url: url.pathname, auth: req.headers()["authorization"], body });
      const json = (status: number, data: unknown) => route.fulfill({ status, headers: { ...cors, "content-type": "application/json" }, body: JSON.stringify(data) });
      if (req.headers()["authorization"] !== "Bearer GOOD-TOKEN") return json(401, { message: "Bad credentials" });
      if (req.method() === "POST" && url.pathname === "/gists") {
        const id = `gist${++n}`;
        gists.set(id, body.files["ai-daily-backup.json"].content);
        return json(201, { id });
      }
      const m = url.pathname.match(/^\/gists\/(\w+)$/);
      if (m && gists.has(m[1])) {
        if (req.method() === "PATCH") {
          gists.set(m[1], body.files["ai-daily-backup.json"].content);
          return json(200, { id: m[1] });
        }
        return json(200, { id: m[1], files: { "ai-daily-backup.json": { content: gists.get(m[1]), truncated: false } } });
      }
      return json(404, { message: "Not Found" });
    });
  }
  return { gists, requests, install };
}

const entry = (idea: string) => ({
  id: idea, date: "2026-12-02", idea, expression: "-rank(close)", settings: "", data_category: "price", sharpe: 1, fitness: null,
  turnover: null, drawdown: null, max_corr: null, passed: true, why: "", next: "",
});

async function seedJournal(page: Page, idea: string) {
  await page.goto("settings");
  await page.evaluate((e) => localStorage.setItem("ai-daily:quant:v1", JSON.stringify({ version: 1, journal: [e] })), entry(idea));
  await page.reload();
}

async function fillSync(page: Page, o: { token?: string; pass?: string; gist?: string; remember?: boolean }) {
  await page.locator("#sync-token").fill(o.token ?? "GOOD-TOKEN");
  await page.locator("#sync-pass").fill(o.pass ?? "cum-mat-khau-dai");
  await page.locator("#sync-gist").fill(o.gist ?? "");
  if (o.remember) await page.locator("#sync-remember").check();
}

test.describe("Đồng bộ qua Gist mã hóa", () => {
  test("hai thiết bị gộp dữ liệu, Gist chỉ chứa bản mã hóa, token không rò vào localStorage", async ({ browser }) => {
    const gh = fakeGitHub();
    const ctxA = await browser.newContext({ locale: "vi-VN" });
    const ctxB = await browser.newContext({ locale: "vi-VN" });
    await gh.install(ctxA);
    await gh.install(ctxB);
    const a = await ctxA.newPage();
    const b = await ctxB.newPage();
    const base = test.info().project.use.baseURL!;

    await a.goto(`${base}settings`);
    await seedJournal(a, "Alpha bí mật của máy A");
    await fillSync(a, {});
    await a.locator("#sync-run").click();
    await expect(a.locator("#sync-msg")).toContainText("Đã tạo Gist mới");
    const gistId = await a.locator("#sync-gist").inputValue();
    expect(gistId).toMatch(/^gist\d+$/);
    const stored = gh.gists.get(gistId)!;
    expect(stored).not.toContain("Alpha bí mật");
    expect(stored).not.toContain("rank");
    expect(JSON.parse(stored).app).toBe("ai-daily-sync");
    expect(gh.requests[0].body.public).toBe(false);
    expect(gh.requests[0].auth).toBe("Bearer GOOD-TOKEN");

    // Mặc định token và cụm mật khẩu chỉ ở sessionStorage.
    const keys = await a.evaluate(() => ({ local: Object.keys(localStorage), session: Object.keys(sessionStorage) }));
    expect(keys.local).not.toContain("ai-daily:sync:secret");
    expect(keys.session).toContain("ai-daily:sync:secret");
    const localDump = await a.evaluate(() => JSON.stringify({ ...localStorage }));
    expect(localDump).not.toContain("GOOD-TOKEN");
    expect(localDump).not.toContain("cum-mat-khau-dai");

    await seedJournal(b, "Alpha của máy B");
    await fillSync(b, { gist: gistId });
    await b.locator("#sync-run").click();
    await expect(b.locator("#sync-msg")).toContainText("Nhận thêm: 1 mục nhật ký");
    const bState = await b.evaluate(() => JSON.parse(localStorage.getItem("ai-daily:quant:v1")!));
    expect(bState.journal.map((e: any) => e.idea).sort()).toEqual(["Alpha bí mật của máy A", "Alpha của máy B"]);

    await a.reload();
    await fillSync(a, { gist: gistId });
    await a.locator("#sync-run").click();
    await expect(a.locator("#sync-msg")).toContainText("Nhận thêm: 1 mục nhật ký");
    const aState = await a.evaluate(() => JSON.parse(localStorage.getItem("ai-daily:quant:v1")!));
    expect(aState.journal).toHaveLength(2);
    await ctxA.close();
    await ctxB.close();
  });

  test("sai cụm mật khẩu: báo lỗi, không ghi đè Gist; token sai: báo token sai", async ({ browser }) => {
    const gh = fakeGitHub();
    const ctx = await browser.newContext({ locale: "vi-VN" });
    await gh.install(ctx);
    const page = await ctx.newPage();
    await page.goto(`${test.info().project.use.baseURL}settings`);
    await fillSync(page, {});
    await page.locator("#sync-run").click();
    await expect(page.locator("#sync-msg")).toContainText("Đã tạo Gist mới");
    const id = await page.locator("#sync-gist").inputValue();
    const before = gh.gists.get(id);
    await fillSync(page, { gist: id, pass: "mat-khau-sai-roi" });
    await page.locator("#sync-run").click();
    await expect(page.locator("#sync-msg")).toContainText("Sai cụm mật khẩu");
    expect(gh.gists.get(id)).toBe(before);
    await fillSync(page, { gist: id, token: "TOKEN-SAI" });
    await page.locator("#sync-run").click();
    await expect(page.locator("#sync-msg")).toContainText("Token sai");
    await fillSync(page, { gist: "khongco", pass: "cum-mat-khau-dai" });
    await page.locator("#sync-run").click();
    await expect(page.locator("#sync-msg")).toContainText("Không thấy Gist");
    await ctx.close();
  });

  test("kiểm tra đầu vào, ghi nhớ trên thiết bị và quên token", async ({ browser }) => {
    const gh = fakeGitHub();
    const ctx = await browser.newContext({ locale: "vi-VN" });
    await gh.install(ctx);
    const page = await ctx.newPage();
    await page.goto(`${test.info().project.use.baseURL}settings`);
    await page.locator("#sync-run").click();
    await expect(page.locator("#sync-msg")).toContainText("nhập token");
    await page.locator("#sync-token").fill("GOOD-TOKEN");
    await page.locator("#sync-pass").fill("ngan");
    await page.locator("#sync-run").click();
    await expect(page.locator("#sync-msg")).toContainText("ít nhất 8 ký tự");
    expect(gh.requests).toHaveLength(0);
    await fillSync(page, { remember: true });
    await page.locator("#sync-run").click();
    await expect(page.locator("#sync-msg")).toContainText("Đã tạo Gist mới");
    await page.reload();
    await expect(page.locator("#sync-token")).toHaveValue("GOOD-TOKEN");
    await expect(page.locator("#sync-remember")).toBeChecked();
    // Token không nằm trong file xuất của ứng dụng.
    const [dl] = await Promise.all([page.waitForEvent("download"), page.getByRole("button", { name: "Xuất JSON" }).click()]);
    const text = readFileSync((await dl.path())!, "utf-8");
    expect(text).not.toContain("GOOD-TOKEN");
    expect(text).not.toContain("cum-mat-khau-dai");
    await page.getByRole("button", { name: "Quên token" }).click();
    await expect(page.locator("#sync-token")).toHaveValue("");
    await page.reload();
    await expect(page.locator("#sync-token")).toHaveValue("");
    await expect(page.locator("#sync-gist")).not.toHaveValue("");
    await ctx.close();
  });
});

// ---------------------------------------------------------------- buổi học dẫn đường
test.describe("Buổi học tối nay", () => {
  const MON = new Date("2026-11-30T20:00:00+07:00");

  test("thứ Hai: các bước xác suất, bước tự nhận biết cập nhật sau khi làm bài", async ({ page }) => {
    await page.clock.setFixedTime(MON);
    await page.goto("quant");
    await page.getByRole("link", { name: /Bắt đầu buổi học tối nay/ }).click();
    await expect(page).toHaveURL(/quant\/session$/);
    await expect(page.locator("#session-sub")).toContainText("Thứ Hai");
    await expect(page.locator("#session-sub")).toContainText("Xác suất và thống kê");
    for (const id of ["review-due", "problem-of-day", "extra-problem", "mock"]) await expect(page.locator(`[data-step="${id}"]`)).toBeVisible();
    await expect(page.locator("#session-progress")).toHaveText("1/3 bước bắt buộc");
    await expect(page.locator('[data-step="problem-of-day"] input')).toBeDisabled();

    await page.locator('[data-step="problem-of-day"] a').click();
    await page.getByRole("button", { name: "Hiện lời giải" }).click();
    await page.getByRole("button", { name: "Tôi làm đúng" }).click();
    await page.goBack();
    await expect(page.locator('[data-step="problem-of-day"] input')).toBeChecked();
    await expect(page.locator("#session-progress")).toHaveText("2/3 bước bắt buộc");

    await page.getByRole("button", { name: "Kết thúc buổi học" }).click();
    await expect(page.locator("#summary-list")).toContainText("1 lượt làm bài xác suất hôm nay, 1 đúng");
    await expect(page.locator("#summary-list")).toContainText("Còn bước chưa xong");
  });

  test("bài làm sai hôm trước hiện ở đầu buổi hôm sau như bài đến hạn", async ({ page }) => {
    await page.clock.setFixedTime(new Date("2026-11-29T20:00:00+07:00"));
    await page.goto("quant/problem/tin-hieu-mua-bayes");
    await page.getByRole("button", { name: "Hiện lời giải" }).click();
    await page.getByRole("button", { name: "Tôi làm sai" }).click();
    await page.clock.setFixedTime(MON);
    await page.goto("quant/session");
    const first = page.locator("#steps li").first();
    await expect(first).toContainText("Ôn 1 bài đến hạn");
    await expect(first.locator("a")).toHaveAttribute("href", /tin-hieu-mua-bayes/);
    await expect(first.locator("input")).not.toBeChecked();
  });

  test("thứ Sáu: bước tự tick được lưu qua tải lại", async ({ page }) => {
    await page.clock.setFixedTime(new Date("2026-12-04T20:00:00+07:00"));
    await page.goto("quant/session");
    const box = page.locator('[data-step="read-finance"] input');
    await expect(box).not.toBeChecked();
    await box.check();
    await page.reload();
    await expect(page.locator('[data-step="read-finance"] input')).toBeChecked();
    await expect(page.locator('[data-step="read-finance"] .mark')).toContainText("bạn tự tick");
  });

  test("thứ Ba: ghi nhật ký alpha làm bước nhật ký tự xong", async ({ page }) => {
    await page.clock.setFixedTime(new Date("2026-12-01T21:00:00+07:00"));
    await page.goto("quant/journal");
    await page.locator('input[name="idea"]').fill("Ý tưởng thử");
    await page.getByRole("button", { name: "Ghi vào nhật ký" }).click();
    await page.goto("quant/session");
    await expect(page.locator('[data-step="journal"] input')).toBeChecked();
  });

  test("không tràn ngang trên điện thoại", async ({ page }) => {
    await page.goto("quant/session");
    expect(await page.evaluate(() => document.documentElement.scrollWidth - window.innerWidth)).toBeLessThanOrEqual(1);
  });
});

// ---------------------------------------------------------------- duyệt nội dung
test.describe("Duyệt nội dung", () => {
  test("liệt kê mọi bản nháp, tick đủ tiêu chí thì sinh lệnh make approve, lưu qua tải lại", async ({ page }) => {
    await page.goto("duyet");
    await expect(page.locator("#rv-sub")).toContainText("đang là bản nháp");
    const total = await page.locator(".rv-item").count();
    expect(total).toBeGreaterThanOrEqual(107);
    await expect(page.locator("#cmd")).toHaveValue("");
    await expect(page.getByRole("button", { name: "Sao chép lệnh" })).toBeDisabled();

    await page.getByRole("button", { name: "Alpha" }).click();
    const item = page.locator(".rv-item").first();
    const ref = await item.getAttribute("data-ref");
    expect(ref).toMatch(/^alpha:/);
    await item.locator("summary").click();
    const boxes = item.locator('input[type="checkbox"]');
    expect(await boxes.count()).toBe(3);
    await boxes.nth(0).check();
    await expect(page.locator("#cmd")).toHaveValue("", "mới đủ 1/3 tiêu chí");
    await boxes.nth(1).check();
    await boxes.nth(2).check();
    await expect(page.locator("#cmd")).toHaveValue(`make approve ARGS="${ref}"`);
    await expect(page.locator("#ready-count")).toHaveText("1");
    await expect(page.getByRole("button", { name: "Sao chép lệnh" })).toBeEnabled();

    await page.reload();
    await page.getByRole("button", { name: "Alpha" }).click();
    await expect(page.locator("#cmd")).toHaveValue(`make approve ARGS="${ref}"`);
    const state = await page.evaluate(() => JSON.parse(localStorage.getItem("ai-daily:quant:v1")!));
    expect(state.review[ref!]).toHaveLength(3);
  });

  test("trang chỉ ghi tiêu chí, không đổi nội dung; có đường dẫn tới bài và file nguồn", async ({ page }) => {
    await page.goto("duyet");
    const item = page.locator(".rv-item").first();
    await item.locator("summary").click();
    await expect(item.getByRole("link", { name: "Mở để đọc" })).toHaveAttribute("href", /\/(lesson|quant)\//);
    await expect(item.locator("code")).toContainText(/\.md$/);
    await expect(page.locator(".abstract")).toContainText("Không có chế độ \"duyệt tất cả\"");
  });
});

// ---------------------------------------------------------------- sức khỏe
test.describe("Theo dõi sức khỏe", () => {
  test("dữ liệu tươi: không có cảnh báo; dữ liệu cũ hơn 30 giờ: có thanh cảnh báo", async ({ page }) => {
    await page.clock.setFixedTime(new Date("2026-12-03T05:00:00Z"));
    await page.goto("");
    await expect(page.locator("#stale-note")).toBeHidden();
    await page.clock.setFixedTime(new Date("2026-12-04T12:00:00Z"));
    await page.goto("");
    await expect(page.locator("#stale-note")).toBeVisible();
    await expect(page.locator("#stale-note")).toContainText("giờ tuổi");
    await page.clock.setFixedTime(new Date("2026-12-10T12:00:00Z"));
    await page.goto("");
    await expect(page.locator("#stale-note")).toContainText("ngày tuổi");
    await expect(page.locator("#stale-note")).toContainText("make health");
  });

  test("/status có cột số ngày lỗi liên tiếp", async ({ page }) => {
    await page.goto("status");
    await expect(page.getByRole("columnheader", { name: "Lỗi liên tiếp" })).toBeVisible();
    const cells = await page.locator("table").first().locator("tbody tr td:last-child").allTextContents();
    expect(cells.length).toBeGreaterThan(5);
    expect(cells.every((c) => /^\d+$/.test(c.trim()))).toBe(true);
  });

  test("chân trang có liên kết Duyệt nội dung", async ({ page }) => {
    await page.goto("");
    await expect(page.locator(".footer-links").getByRole("link", { name: "Duyệt nội dung" })).toBeVisible();
  });
});

test.describe("Số liệu vận hành", () => {
  test("/status có số ngày, chuỗi ngày, độ trễ và bảng tỉ lệ thành công từng nguồn", async ({ page }) => {
    await page.goto("status");
    await expect(page.getByRole("heading", { name: "Số liệu vận hành" })).toBeVisible();
    await expect(page.locator("#ops ~ .facts")).toContainText("Ngày có bản tin");
    const rows = page.locator("#ops-sources tbody tr");
    expect(await rows.count()).toBeGreaterThan(5);
    const rates = await rows.locator("td:last-child").allTextContents();
    expect(rates.every((r) => /^(\d{1,3}%|—)$/.test(r.trim()))).toBe(true);
  });
});
