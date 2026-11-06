import { store } from "../store.js";
import { esc } from "../utils.js";
import { renderBrowse, updateChartChip } from "./browse.js";
import { renderOverview } from "./overview.js";

export function showTab(name) {
  document.querySelectorAll(".tab").forEach((el) => {
    el.classList.toggle("active", el.id === "tab-" + name);
  });
  document.querySelectorAll("nav.tabs button").forEach((btn) => {
    btn.classList.toggle("active", btn.getAttribute("data-tab") === name);
  });
}

export function setSeg(containerId, src) {
  document.querySelectorAll("#" + containerId + " button").forEach((btn) => {
    btn.classList.toggle("active", btn.getAttribute("data-src") === src);
  });
}

export function setSrc(src) {
  store.src = src;
  setSeg("src-seg", src);
  setSeg("browse-src-seg", src);
  renderOverview();
  renderBrowse();
}

export function clearChartFilter(rerender) {
  store.chartFilter = null;
  const q = document.getElementById("q");
  const topicSel = document.getElementById("topic-filter");
  if (q) q.value = "";
  if (topicSel) topicSel.value = "";
  updateChartChip();
  if (rerender !== false) {
    renderOverview();
    renderBrowse();
  }
}

export function applyChartFilter(kind, value) {
  if (kind !== "topic") return;
  store.chartFilter = { kind, value };
  const q = document.getElementById("q");
  const topicSel = document.getElementById("topic-filter");
  if (q) q.value = "";
  if (topicSel) topicSel.value = value;
  updateChartChip();
  showTab("browse");
  renderOverview();
  document.getElementById("topic-filter").value = value;
  renderBrowse();
  const grid = document.getElementById("work-grid");
  if (grid) grid.scrollIntoView({ behavior: "smooth", block: "start" });
}

/** Build source segment buttons from sources.json */
export function mountSourceSegments() {
  ["src-seg", "browse-src-seg"].forEach((id) => {
    const sources = store.sources.filter((s) => id !== "src-seg" || s.id !== "pcgai");
    const html = [
      `<button type="button" data-src="both" class="active">全部赛事</button>`,
      ...sources.map((s) => {
        const note = s.id === "pcgai" ? '<span class="note-pill">获奖12</span>' : "";
        return `<button type="button" data-src="${esc(s.id)}">${esc(s.label)}${note}</button>`;
      }),
    ].join("");
    const el = document.getElementById(id);
    if (el) el.innerHTML = html;
  });
}
