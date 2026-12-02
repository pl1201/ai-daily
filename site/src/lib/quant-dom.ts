// Tiện ích DOM dùng chung cho các trang Quant (chỉ chạy ở trình duyệt). Luôn dùng textContent, không innerHTML.
export const $ = <T extends HTMLElement>(id: string) => document.getElementById(id) as T;

export function el<K extends keyof HTMLElementTagNameMap>(
  tag: K,
  props: Partial<HTMLElementTagNameMap[K]> & { class?: string } = {},
  ...children: (Node | string)[]
): HTMLElementTagNameMap[K] {
  const { class: cls, ...rest } = props as any;
  const node = Object.assign(document.createElement(tag), rest) as HTMLElementTagNameMap[K];
  if (cls) node.className = cls;
  node.append(...children);
  return node;
}

export function download(filename: string, text: string, mime: string) {
  const url = URL.createObjectURL(new Blob([text], { type: mime }));
  const a = Object.assign(document.createElement("a"), { href: url, download: filename });
  document.body.append(a);
  a.click();
  a.remove();
  URL.revokeObjectURL(url);
}

export const fmtClock = (s: number) => {
  const m = Math.floor(Math.abs(s) / 60);
  return `${s < 0 ? "-" : ""}${String(m).padStart(2, "0")}:${String(Math.abs(s) % 60).padStart(2, "0")}`;
};

export const newId = () => `${Date.now().toString(36)}${Math.random().toString(36).slice(2, 7)}`;
