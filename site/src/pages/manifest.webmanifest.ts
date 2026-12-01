// Web App Manifest: cài lên màn hình chính (Android và iOS qua apple-touch-icon trong Base.astro).
export function GET() {
  const base = import.meta.env.BASE_URL.replace(/\/$/, "");
  const manifest = {
    name: "Học mỗi ngày",
    short_name: "Học mỗi ngày",
    description: "Tin dev và AI, repo mới, paper mới và một bài học mỗi ngày.",
    lang: "vi",
    start_url: `${base}/`,
    scope: `${base}/`,
    display: "standalone",
    background_color: "#fafaf7",
    theme_color: "#0b5cad",
    icons: [
      { src: `${base}/icons/icon-192.png`, sizes: "192x192", type: "image/png" },
      { src: `${base}/icons/icon-512.png`, sizes: "512x512", type: "image/png" },
      { src: `${base}/icons/icon-maskable-512.png`, sizes: "512x512", type: "image/png", purpose: "maskable" },
    ],
  };
  return new Response(JSON.stringify(manifest, null, 2), {
    headers: { "content-type": "application/manifest+json" },
  });
}
