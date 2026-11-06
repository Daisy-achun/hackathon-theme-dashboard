import { initStore, store } from "./store.js";
import { renderBrowse, updateChartChip } from "./ui/browse.js";
import { renderEvents } from "./ui/events.js";
import { renderOverview } from "./ui/overview.js";
import {
  applyChartFilter,
  clearChartFilter,
  mountSourceSegments,
  setSrc,
  showTab,
} from "./ui/shell.js";

function bindInteractions() {
  document.getElementById("compare-metric").addEventListener("click", (e) => {
    const btn = e.target.closest("button[data-metric]");
    if (!btn) return;
    store.compareMetric = btn.getAttribute("data-metric");
    renderOverview();
  });

  document.getElementById("tabs").addEventListener("click", (e) => {
    const btn = e.target.closest("button[data-tab]");
    if (!btn) return;
    showTab(btn.getAttribute("data-tab"));
  });

  function bindSrc(id) {
    document.getElementById(id).addEventListener("click", (e) => {
      const btn = e.target.closest("button[data-src]");
      if (!btn) return;
      setSrc(btn.getAttribute("data-src"));
    });
  }
  bindSrc("src-seg");
  bindSrc("browse-src-seg");

  ["q", "topic-filter"].forEach((id) => {
    const el = document.getElementById(id);
    el.addEventListener("input", () => {
      if (store.chartFilter) {
        const topicVal = document.getElementById("topic-filter").value;
        if (store.chartFilter.kind === "topic" && topicVal !== store.chartFilter.value) {
          store.chartFilter = null;
          updateChartChip();
          renderOverview();
        }
      }
      renderBrowse();
    });
    el.addEventListener("change", () => el.dispatchEvent(new Event("input")));
  });

  document.getElementById("chart-filter-clear").addEventListener("click", () => clearChartFilter(true));

  document.body.addEventListener("click", (e) => {
    const row = e.target.closest("[data-kind][data-value]");
    if (!row) return;
    applyChartFilter(row.getAttribute("data-kind"), row.getAttribute("data-value"));
  });
  document.body.addEventListener("keydown", (e) => {
    if (e.key !== "Enter" && e.key !== " ") return;
    const row = e.target.closest("[data-kind][data-value]");
    if (!row) return;
    e.preventDefault();
    applyChartFilter(row.getAttribute("data-kind"), row.getAttribute("data-value"));
  });
}

function showBootError(err) {
  const main = document.querySelector("main");
  if (!main) return;
  main.innerHTML =
    `<div class="app-boot error">` +
    `<h2>看板加载失败</h2>` +
    `<p>${String(err && err.message ? err.message : err)}</p>` +
    `<p>请在项目根目录执行 <code>python3 -m http.server 8765</code>，然后打开 <code>/app/</code>。</p>` +
    `</div>`;
}

async function main() {
  try {
    await initStore("./data/");
  } catch (err) {
    console.error(err);
    showBootError(err);
    return;
  }

  mountSourceSegments();

  const footer = document.querySelector("footer.page");
  if (footer) footer.textContent = "青年需求 · 七个目标领域 · 原始作品与筛选依据见原帖浏览";

  renderEvents();
  bindInteractions();
  setSrc("both");
}

main();
