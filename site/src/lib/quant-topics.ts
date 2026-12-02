// Nhãn tiếng Việt cho chủ đề bài xác suất và thứ trong tuần. Không phụ thuộc Astro nên dùng được ở cả trình duyệt.
export const TOPIC_LABEL: Record<string, string> = {
  "conditional-bayes": "Xác suất có điều kiện và Bayes",
  "indicator-expectation": "Kỳ vọng và biến chỉ thị",
  "order-statistics": "Order statistics",
  "random-walk": "Random walk",
  martingale: "Martingale",
  "markov-chain": "Chuỗi Markov",
  brainteaser: "Brainteaser",
  statistics: "Thống kê",
};

export const FAMILY_LABEL: Record<string, string> = {
  reversal: "Đảo chiều",
  momentum: "Động lượng",
  volatility: "Biến động",
  "gap-intraday": "Khe hở và trong ngày",
  volume: "Khối lượng",
  liquidity: "Thanh khoản",
};

export const WEEKDAY_LABEL: Record<string, string> = {
  mon: "Thứ Hai",
  tue: "Thứ Ba",
  wed: "Thứ Tư",
  thu: "Thứ Năm",
  fri: "Thứ Sáu",
  sat: "Thứ Bảy",
  sun: "Chủ nhật",
};

/** 2026-12-20 -> 20/12/2026 */
export const fmtDay = (iso: string) => iso.split("-").reverse().join("/");

export const DIFFICULTY_LABEL = ["", "Rất dễ", "Dễ", "Vừa", "Khó", "Rất khó"];
