// Nút Lưu / Đã đọc trên thẻ tin và phím tắt. Chạy ở phía trình duyệt; trạng thái nằm trong localStorage.
import { todayVN } from "./schedule.ts";
import { SHORTCUT_HELP, nextIndex, shortcutAction } from "./shortcuts.ts";
import { load, save, type AppState } from "./state.ts";

const cards = () => Array.from(document.querySelectorAll<HTMLElement>("[data-item]"));
let state: AppState = load();
let current = -1;

function paint(card: HTMLElement) {
  const id = card.dataset.id!;
  const saved = Boolean(state.saved[id]);
  const read = Boolean(state.read[id]);
  card.classList.toggle("is-saved", saved);
  card.classList.toggle("is-read", read);
  const set = (act: string, on: boolean) => {
    const b = card.querySelector<HTMLButtonElement>(`[data-act="${act}"]`);
    if (b) b.setAttribute("aria-pressed", String(on));
  };
  set("save", saved);
  set("read", read);
}

function commit(next: AppState, card: HTMLElement) {
  state = next;
  save(state);
  paint(card);
}

function toggleSave(card: HTMLElement) {
  const id = card.dataset.id!;
  const saved = { ...state.saved };
  if (saved[id]) delete saved[id];
  else
    saved[id] = {
      saved_at: todayVN(),
      snapshot: { title: card.dataset.title ?? "", url: card.dataset.url ?? "", source: card.dataset.source ?? "" },
    };
  commit({ ...state, saved }, card);
}

function markRead(card: HTMLElement, on = true) {
  const id = card.dataset.id!;
  const read = { ...state.read };
  if (on) read[id] = todayVN();
  else delete read[id];
  commit({ ...state, read }, card);
}

function select(index: number) {
  const list = cards();
  if (index < 0 || index >= list.length) return;
  list[current]?.classList.remove("is-current");
  current = index;
  list[current].classList.add("is-current");
  list[current].focus({ preventScroll: true });
  list[current].scrollIntoView({ block: "center", behavior: matchMedia("(prefers-reduced-motion: reduce)").matches ? "auto" : "smooth" });
}

function helpDialog(): HTMLDialogElement {
  let dlg = document.getElementById("shortcut-help") as HTMLDialogElement | null;
  if (!dlg) {
    dlg = document.createElement("dialog");
    dlg.id = "shortcut-help";
    dlg.setAttribute("aria-label", "Phím tắt");
    const rows = SHORTCUT_HELP.map((r) => `<tr><td><kbd>${r.keys}</kbd></td><td>${r.text}</td></tr>`).join("");
    dlg.innerHTML = `<h2>Phím tắt</h2><table>${rows}</table><form method="dialog"><button>Đóng</button></form>`;
    document.body.append(dlg);
  }
  return dlg;
}

function init() {
  cards().forEach(paint);

  document.addEventListener("click", (ev) => {
    const target = ev.target as HTMLElement;
    const card = target.closest<HTMLElement>("[data-item]");
    if (!card) return;
    const btn = target.closest<HTMLButtonElement>("[data-act]");
    if (btn?.dataset.act === "save") toggleSave(card);
    else if (btn?.dataset.act === "read") markRead(card, btn.getAttribute("aria-pressed") !== "true");
    else if (target.closest("[data-item-link]")) markRead(card); // mở bài gốc thì coi như đã đọc
  });

  document.addEventListener("keydown", (ev) => {
    const t = ev.target as HTMLElement | null;
    const action = shortcutAction({
      key: ev.key,
      ctrlKey: ev.ctrlKey,
      metaKey: ev.metaKey,
      altKey: ev.altKey,
      targetTag: t?.tagName,
      isContentEditable: t?.isContentEditable,
    });
    if (!action) return;
    const list = cards();
    if (action === "next" || action === "prev") {
      ev.preventDefault();
      select(nextIndex(current, action, list.length));
    } else if (action === "open" && list[current]) {
      ev.preventDefault();
      const link = list[current].querySelector<HTMLAnchorElement>("[data-item-link]");
      if (link) {
        markRead(list[current]);
        window.open(link.href, "_blank", "noopener,noreferrer");
      }
    } else if (action === "save" && list[current]) {
      ev.preventDefault();
      toggleSave(list[current]);
    } else if (action === "search") {
      ev.preventDefault();
      location.href = document.querySelector<HTMLAnchorElement>("[data-search-link]")?.href ?? "search";
    } else if (action === "help") {
      ev.preventDefault();
      const dlg = helpDialog();
      if (dlg.open) dlg.close();
      else dlg.showModal();
    } else if (action === "close") {
      (document.getElementById("shortcut-help") as HTMLDialogElement | null)?.close();
    }
  });
}

if (document.readyState === "loading") document.addEventListener("DOMContentLoaded", init);
else init();
