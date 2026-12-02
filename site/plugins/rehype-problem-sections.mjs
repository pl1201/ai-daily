// Bài xác suất (quant/problems/*.md): gom nội dung theo mục `## Đề`, `## Gợi ý`, `## Lời giải` thành các <section>.
// Gợi ý và lời giải có `hidden` để trang chỉ hiện khi người học bấm (không có JS thì <noscript> mở hết).
// Chỉ áp dụng cho file trong quant/problems/, không đụng tới bài học.
const PARTS = { "Đề": "de", "Gợi ý": "goi-y", "Lời giải": "loi-giai" };

const textOf = (node) =>
  node.type === "text" ? node.value : (node.children ?? []).map(textOf).join("");

export default function rehypeProblemSections() {
  return (tree, file) => {
    const path = String(file.path ?? "").replaceAll("\\", "/");
    if (!path.includes("/quant/problems/")) return;
    const out = [];
    let current = null;
    for (const node of tree.children) {
      if (node.type === "element" && node.tagName === "h2") {
        const part = PARTS[textOf(node).trim()];
        if (part) {
          current = {
            type: "element",
            tagName: "section",
            properties: { className: ["part"], dataPart: part, hidden: part !== "de" },
            children: [node],
          };
          out.push(current);
          continue;
        }
        current = null;
      }
      (current ? current.children : out).push(node);
    }
    tree.children = out;
  };
}
