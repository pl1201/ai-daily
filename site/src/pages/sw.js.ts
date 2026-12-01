// Service worker, sinh lúc build để có phiên bản cache mới mỗi lần deploy (xóa cache cũ khi kích hoạt).
// Chiến lược:
//  - điều hướng (HTML): ưu tiên mạng, rơi về cache, rồi trang /offline
//  - tài nguyên cùng nguồn khác (css, js, json, ảnh): trả cache ngay, cập nhật nền (stale-while-revalidate)
//  - trang Hôm nay yêu cầu nạp sẵn bài học của ngày qua postMessage {type: "precache", urls}
export function GET() {
  const base = import.meta.env.BASE_URL.replace(/\/$/, "");
  const version = new Date().toISOString();
  const script = `
const VERSION = ${JSON.stringify(version)};
const CACHE = "ai-daily-" + VERSION;
const BASE = ${JSON.stringify(base)};
const SHELL = [BASE + "/", BASE + "/offline", BASE + "/review", BASE + "/content.json", BASE + "/manifest.webmanifest"];

self.addEventListener("install", (event) => {
  event.waitUntil((async () => {
    const cache = await caches.open(CACHE);
    // addAll hỏng nếu một URL hỏng; thêm từng cái để một URL lỗi không làm hỏng cả lần cài.
    await Promise.all(SHELL.map((url) => cache.add(url).catch(() => {})));
    await self.skipWaiting();
  })());
});

self.addEventListener("activate", (event) => {
  event.waitUntil((async () => {
    const keys = await caches.keys();
    await Promise.all(keys.filter((k) => k.startsWith("ai-daily-") && k !== CACHE).map((k) => caches.delete(k)));
    await self.clients.claim();
  })());
});

self.addEventListener("message", (event) => {
  if (event.data && event.data.type === "precache" && Array.isArray(event.data.urls)) {
    event.waitUntil((async () => {
      const cache = await caches.open(CACHE);
      await Promise.all(event.data.urls.map((url) => cache.add(url).catch(() => {})));
    })());
  }
});

self.addEventListener("fetch", (event) => {
  const req = event.request;
  if (req.method !== "GET") return;
  const url = new URL(req.url);
  if (url.origin !== self.location.origin || !url.pathname.startsWith(BASE + "/")) return;
  if (req.headers.has("range")) return;

  if (req.mode === "navigate") {
    event.respondWith((async () => {
      try {
        const fresh = await fetch(req);
        if (fresh.ok) (await caches.open(CACHE)).put(req, fresh.clone());
        return fresh;
      } catch {
        return (await caches.match(req, { ignoreSearch: true })) || (await caches.match(BASE + "/offline")) || Response.error();
      }
    })());
    return;
  }

  event.respondWith((async () => {
    const cache = await caches.open(CACHE);
    const cached = await cache.match(req);
    const network = fetch(req).then((res) => { if (res.ok) cache.put(req, res.clone()); return res; }).catch(() => null);
    return cached || (await network) || Response.error();
  })());
});
`;
  return new Response(script, { headers: { "content-type": "application/javascript; charset=utf-8" } });
}
