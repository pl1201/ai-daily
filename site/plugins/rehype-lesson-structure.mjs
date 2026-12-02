// Bài học: bọc mục `##` đầu tiên ("Vì sao cần biết") thành khối "Tóm tắt" kiểu bài báo (class `abstract`).
// Giữ nguyên thẻ h2 (vẫn có trong DOM, vẫn đọc được bằng trình đọc màn hình) nên cấu trúc 7 mục không đổi.
// Áp dụng cho file trong lessons/ và quant/alphas/ (mục đầu của alpha là "Ý tưởng kinh tế").
export default function rehypeLessonStructure() {
  return (tree, file) => {
    const path = String(file.path ?? "").replaceAll("\\", "/");
    if (!path.includes("/lessons/") && !path.includes("/quant/alphas/")) return;
    const first = tree.children.findIndex((n) => n.type === "element" && n.tagName === "h2");
    if (first < 0) return;
    let end = tree.children.findIndex((n, i) => i > first && n.type === "element" && n.tagName === "h2");
    if (end < 0) end = tree.children.length;
    const section = {
      type: "element",
      tagName: "section",
      properties: { className: ["abstract"], ariaLabel: "Tóm tắt" },
      children: tree.children.slice(first, end),
    };
    tree.children.splice(first, end - first, section);
  };
}
