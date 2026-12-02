import { defineConfig, devices } from "@playwright/test";

// Chạy trên bản build thật (có Pagefind và service worker), dữ liệu mẫu offline: không cần mạng.
// Dev server của Astro không có chỉ mục tìm kiếm và không đăng ký service worker như bản build.
const PORT = 4321;

export default defineConfig({
  testDir: "./e2e",
  timeout: 45_000, // có test duyệt 11 trang; máy chậm vẫn đủ thời gian
  expect: { timeout: 7_000 },
  fullyParallel: false, // dùng chung một máy chủ; trạng thái nằm trong từng context nên song song vẫn an toàn, nhưng giữ đơn giản
  retries: process.env.CI ? 1 : 0,
  // Máy local: nhiều worker cùng đánh vào một server preview làm điều hướng treo ngẫu nhiên; 2 worker vừa ổn định vừa nhanh hơn.
  workers: process.env.CI ? undefined : 2,
  reporter: process.env.CI ? [["list"], ["html", { open: "never" }]] : "list",
  use: {
    // 127.0.0.1, không phải localhost: trên Windows localhost thử IPv6 (::1) trước trong khi server chỉ nghe IPv4,
    // làm lượt tải đầu của mỗi worker có thể treo tới hết thời gian chờ.
    baseURL: `http://127.0.0.1:${PORT}/ai-daily/`,
    trace: "retain-on-failure",
    locale: "vi-VN",
    timezoneId: "Asia/Ho_Chi_Minh",
  },
  projects: [
    { name: "desktop", use: { ...devices["Desktop Chrome"] } },
    { name: "mobile", use: { ...devices["Pixel 5"] } },
  ],
  webServer: {
    command: `npm run build && npx astro preview --port ${PORT} --host 127.0.0.1`,
    url: `http://127.0.0.1:${PORT}/ai-daily/`,
    reuseExistingServer: !process.env.CI,
    timeout: 240_000,
    env: { DATA_DIR: "../tests/sample-data" },
  },
});
