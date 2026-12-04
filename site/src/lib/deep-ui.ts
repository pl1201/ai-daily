// Phần tương tác của một gói Đào sâu (dùng cho gói của dự án và gói tự tạo từ paper). Chỉ chạy trong trình duyệt.
import { $, download, el, newId } from "./quant-dom.ts";
import { RUBRIC, STAGES, LEVEL_NAME, exportFilename, tutorPrompt, writeupTemplate, type PackInfo } from "./deepdive.ts";
import {
  addJournal, finishPack, loadDeep, percent, saveDeep, setRubric, setRung, setStage, setWriteup, startPack, type DeepState,
} from "./deep-state.ts";
import { todayVN } from "./schedule.ts";

export function mountPack(pack: PackInfo, stageNotes: string[] = []) {
  const today = todayVN();
  let state: DeepState = loadDeep();
  const commit = (next: DeepState) => {
    state = next;
    saveDeep(state);
    render();
  };

  async function copy(text: string, msg: HTMLElement) {
    try {
      await navigator.clipboard.writeText(text);
      msg.textContent = "Đã sao chép. Dán vào chatbot bạn đang dùng.";
    } catch {
      msg.textContent = "Không sao chép tự động được: hãy chọn đoạn prompt bên dưới và bấm Ctrl+C.";
    }
  }

  function render() {
    const p = state.packs[pack.slug];
    const started = !!p;
    $("deep-status").textContent = !started
      ? "Chưa bắt đầu."
      : p.finished
        ? `Đã xong ngày ${p.finished}.`
        : `Đang làm từ ${p.started} · ${percent(p)}% · ${state.active === pack.slug ? "là gói đang học" : "không phải gói đang học"}`;
    $<HTMLButtonElement>("deep-start").hidden = started && state.active === pack.slug;
    $<HTMLButtonElement>("deep-start").textContent = started ? "Đặt làm gói đang học" : "Bắt đầu gói này";
    $<HTMLButtonElement>("deep-finish").hidden = !started || !!p.finished;
    $<HTMLProgressElement>("deep-bar").value = p?.stages.length ?? 0;

    $("stages").replaceChildren(
      ...STAGES.map((name, i) => {
        const box = el("input", { type: "checkbox", checked: !!p?.stages.includes(i) });
        box.addEventListener("change", () => commit(setStage(startPack(state, pack.slug, today), pack.slug, i, box.checked, today)));
        const li = el("li", {}, el("label", { class: "q-check" }, box, el("span", {}, el("strong", { textContent: `${i + 1}. ${name}` }), ...(stageNotes[i] ? [el("span", { class: "muted step-detail", textContent: stageNotes[i] })] : []))));
        li.dataset.stage = String(i);
        return li;
      }),
    );

    $("ladder").replaceChildren(
      ...pack.ladder.map((r) => {
        const prompt = tutorPrompt(pack, r);
        const msg = el("span", { class: "muted", role: "status" } as Partial<HTMLSpanElement>);
        const btn = el("button", { type: "button", class: "secondary", textContent: "Sao chép prompt" });
        btn.addEventListener("click", () => copy(prompt, msg));
        const box = el("input", { type: "checkbox", checked: !!p?.ladder.includes(r.level) });
        box.addEventListener("change", () => commit(setRung(startPack(state, pack.slug, today), pack.slug, r.level, box.checked, today)));
        const li = el(
          "li",
          { class: "rung" },
          el("p", { class: "eyebrow", textContent: `Bậc ${r.level} · ${LEVEL_NAME[r.level]}` }),
          el("p", { class: "rung-q", textContent: r.question }),
          el("p", { class: "muted", textContent: `Đạt khi: ${r.done_when}` }),
          el("p", { class: "q-actions" }, btn, msg),
          el("details", {}, el("summary", { textContent: "Xem prompt" }), el("pre", { class: "prompt", textContent: prompt })),
          el("label", { class: "q-check" }, box, el("span", { textContent: "Tôi đã đạt bậc này" })),
        );
        li.dataset.level = String(r.level);
        return li;
      }),
    );

    $("rubric").replaceChildren(
      ...RUBRIC.map((r) => {
        const box = el("input", { type: "checkbox", checked: !!p?.rubric.includes(r.id) });
        box.addEventListener("change", () => commit(setRubric(startPack(state, pack.slug, today), pack.slug, r.id, box.checked, today)));
        return el("label", { class: "q-check" }, box, el("span", { textContent: r.text }));
      }),
    );
    const area = $<HTMLTextAreaElement>("writeup");
    if (document.activeElement !== area) area.value = p?.writeup ?? "";

    const entries = state.journal.filter((e) => e.pack === pack.slug).slice().reverse();
    $("journal-list").replaceChildren(
      ...entries.map((e) =>
        el(
          "article",
          { class: "card j-entry" },
          el("p", { class: "meta" }, el("span", { textContent: e.date }), el("span", { textContent: `${e.minutes} phút` })),
          ...(e.understood ? [el("p", { textContent: `Hiểu được: ${e.understood}` })] : []),
          ...(e.stuck ? [el("p", { textContent: `Còn vướng: ${e.stuck}` })] : []),
          ...(e.ai_wrong ? [el("p", { class: "q-bad", textContent: `Gia sư AI sai: ${e.ai_wrong}` })] : []),
        ),
      ),
      ...(entries.length ? [] : [el("p", { class: "muted", textContent: "Chưa có mục nào." })]),
    );
  }

  $("deep-start").addEventListener("click", () => commit(startPack(state, pack.slug, today)));
  $("deep-finish").addEventListener("click", () => {
    if (confirm("Đánh dấu đã xong gói này?")) commit(finishPack(state, pack.slug, today));
  });
  let t = 0;
  $<HTMLTextAreaElement>("writeup").addEventListener("input", (ev) => {
    clearTimeout(t);
    const text = (ev.target as HTMLTextAreaElement).value;
    t = window.setTimeout(() => {
      state = setWriteup(startPack(state, pack.slug, today), pack.slug, text, today);
      saveDeep(state);
      $("writeup-msg").textContent = "Đã lưu bản nháp trong trình duyệt.";
    }, 400);
  });
  $("writeup-template").addEventListener("click", () => {
    const area = $<HTMLTextAreaElement>("writeup");
    if (area.value.trim() && !confirm("Thay nội dung hiện tại bằng khung bài?")) return;
    area.value = writeupTemplate(pack);
    commit(setWriteup(startPack(state, pack.slug, today), pack.slug, area.value, today));
  });
  $("writeup-export").addEventListener("click", () => {
    const text = $<HTMLTextAreaElement>("writeup").value.trim() || writeupTemplate(pack);
    download(exportFilename(pack.title, today), text + "\n", "text/markdown;charset=utf-8");
    $("writeup-msg").textContent = "Đã tạo file .md. Bạn tự chọn nơi đăng.";
  });
  $<HTMLFormElement>("journal-form").addEventListener("submit", (ev) => {
    ev.preventDefault();
    const f = ev.target as HTMLFormElement;
    const val = (n: string) => (f.elements.namedItem(n) as HTMLInputElement).value.trim();
    try {
      commit(addJournal(startPack(state, pack.slug, today), { date: today, pack: pack.slug, understood: val("understood"), stuck: val("stuck"), ai_wrong: val("ai_wrong"), minutes: Number(val("minutes")) || 0 }, newId()));
      f.reset();
      $("journal-msg").textContent = "Đã ghi.";
    } catch (err) {
      $("journal-msg").textContent = err instanceof Error ? err.message : "Không ghi được.";
    }
  });
  render();
}
