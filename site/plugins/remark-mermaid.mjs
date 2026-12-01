// Biến khối ```mermaid thành <pre class="mermaid">; trình duyệt vẽ sau bằng thư viện mermaid (xem MermaidLoader).
import { visit } from "unist-util-visit";

const escapeHtml = (s) => s.replaceAll("&", "&amp;").replaceAll("<", "&lt;").replaceAll(">", "&gt;");

export default function remarkMermaid() {
  return (tree) => {
    visit(tree, "code", (node, index, parent) => {
      if (node.lang !== "mermaid" || !parent || index === undefined) return;
      parent.children[index] = { type: "html", value: `<pre class="mermaid">${escapeHtml(node.value)}</pre>` };
    });
  };
}
