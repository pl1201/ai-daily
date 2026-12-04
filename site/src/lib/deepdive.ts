// Mục "Đào sâu" (ADR-0009): prompt gia sư sao chép, khung bài phân tích, rubric. Thuần hàm, có test.
export interface Rung {
  level: number;
  question: string;
  done_when: string;
}
export interface PackInfo {
  slug: string; // gói của dự án: tên file; gói tự tạo: "paper-<id>"
  title: string;
  domain: "ai" | "quant";
  outcome: string;
  paper: { title: string; url: string };
  ladder: Rung[];
  custom?: boolean;
}

export const STAGES = ["Bản đồ", "Hỏi gia sư", "Đọc mã", "Tự cài lại", "Viết và chia sẻ"] as const;
export const LEVEL_NAME = ["", "Là gì", "Vì sao", "Thế nào", "Đánh đổi", "Mở rộng"];

export const RUBRIC = [
  { id: "problem", text: "Nêu rõ vấn đề và vì sao cách cũ chưa đủ" },
  { id: "derive", text: "Tự dẫn lại công thức hoặc lập luận chính, không chép" },
  { id: "code", text: "Có mã chạy được và kết quả thật" },
  { id: "experiment", text: "Có một thí nghiệm nhỏ của riêng bạn" },
  { id: "limits", text: "Nêu giới hạn và khi nào không nên dùng" },
  { id: "cite", text: "Trích paper và mã nguồn đúng chỗ (mục, công thức, file, dòng)" },
] as const;

/** Thang câu hỏi chung cho gói tự tạo từ một paper bất kỳ (không dùng AI để sinh nội dung). */
export function genericLadder(): Rung[] {
  return [
    { level: 1, question: "Paper giải quyết vấn đề gì, nói bằng một đoạn ngắn?", done_when: "Bạn nói lại được mà không nhìn tài liệu." },
    { level: 2, question: "Cách làm trước đó hỏng hoặc thiếu ở đâu, theo số liệu nào trong paper?", done_when: "Bạn chỉ ra được bảng hoặc hình cụ thể." },
    { level: 3, question: "Dẫn từng bước phương pháp hoặc công thức chính của paper.", done_when: "Bạn tự viết lại được trên giấy." },
    { level: 4, question: "Khi nào phương pháp này tệ hơn cách cũ, và chi phí của nó là gì?", done_when: "Bạn nêu được ít nhất hai giới hạn." },
    { level: 5, question: "Nếu thay đổi một giả định của paper thì điều gì xảy ra? Kiểm bằng thí nghiệm nào?", done_when: "Bạn có một câu hỏi của riêng mình và cách kiểm nó." },
  ];
}

/** Prompt gia sư kiểu Socrates, chống bịa: bắt chỉ ra chỗ trong paper, nói "không chắc" khi không chắc. */
export function tutorPrompt(pack: Pick<PackInfo, "paper" | "domain">, rung: Rung): string {
  const field = pack.domain === "quant" ? "tài chính định lượng" : "AI/ML";
  return [
    `Bạn là gia sư 1-1 về ${field} cho tôi, đang cùng tôi đọc paper "${pack.paper.title}" (${pack.paper.url}).`,
    "Quy tắc:",
    "1. Đừng đưa đáp án ngay. Hỏi ngược tôi một câu để tôi tự nghĩ trước.",
    "2. Mỗi khẳng định phải chỉ ra mục, công thức, bảng hoặc hình trong paper. Không chắc thì nói \"không chắc\", không đoán.",
    "3. Khi tôi trả lời, chỉ ra chỗ sai cụ thể và vì sao.",
    "4. Dùng tiếng Việt, giữ nguyên thuật ngữ tiếng Anh.",
    `Câu hỏi bậc ${rung.level} (${LEVEL_NAME[rung.level]}): ${rung.question}`,
    `Tôi coi là đạt khi: ${rung.done_when}`,
  ].join("\n");
}

/** Khung bài phân tích (Markdown) để bạn viết rồi đăng ở nơi bạn chọn. */
export function writeupTemplate(pack: Pick<PackInfo, "title" | "paper">): string {
  return [
    `# ${pack.title}: phân tích của tôi`,
    "",
    `> Paper: [${pack.paper.title}](${pack.paper.url})`,
    "",
    "## 1. Vấn đề và vì sao cách cũ chưa đủ",
    "",
    "## 2. Trực giác",
    "",
    "## 3. Công thức, tự dẫn lại",
    "",
    "## 4. Mã và kết quả",
    "",
    "## 5. Thí nghiệm nhỏ của tôi",
    "",
    "## 6. Giới hạn",
    "",
    "## Tài liệu",
    "",
    `- ${pack.paper.title}: ${pack.paper.url}`,
    "",
  ].join("\n");
}

export const slugOfPaper = (id: string) => `paper-${id}`;

/** Tên file .md an toàn cho bài viết xuất ra. */
export function exportFilename(title: string, day: string): string {
  const ascii = title
    .normalize("NFD")
    .replace(/[̀-ͯ]/g, "")
    .replace(/đ/g, "d")
    .replace(/Đ/g, "D")
    .toLowerCase()
    .replace(/[^a-z0-9]+/g, "-")
    .replace(/^-|-$/g, "")
    .slice(0, 60);
  return `${day}-${ascii || "bai-phan-tich"}.md`;
}
