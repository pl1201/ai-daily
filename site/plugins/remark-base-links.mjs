// Link nội bộ trong markdown viết dạng "/glossary/kv-cache"; GitHub Pages cần thêm `base` ("/ai-daily").
import { visit } from "unist-util-visit";

export default function remarkBaseLinks({ base = "" } = {}) {
  const prefix = base.replace(/\/$/, "");
  return (tree) => {
    visit(tree, "link", (node) => {
      if (typeof node.url === "string" && node.url.startsWith("/") && !node.url.startsWith("//")) {
        node.url = prefix + node.url;
      }
    });
  };
}
