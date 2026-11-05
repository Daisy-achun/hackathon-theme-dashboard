import { aggregateTopic } from "../aggregate.js";
import { currentPool, srcLabel, store } from "../store.js";
import { esc, setHtml } from "../utils.js";
import { renderBarRows } from "./bars.js";
import { renderCompareHeatmap } from "./heatmap.js";

function renderKpis(list) {
  const n = list.length;
  const rows = aggregateTopic(list, store.topics);
  const top = rows[0];

  setHtml(document.getElementById("overview-kpis"),
    `<div class="kpi"><div class="k">当前 N</div><div class="v">${n} <small>作品</small></div></div>` +
    store.sources.map((s) => {
      const count = list.filter((p) => p.src === s.id).length;
      const label = s.id === "zh" ? "知乎" : s.id === "pcgai" ? "腾讯PCG" : s.label;
      const small = s.id === "pcgai" ? ' <small>获奖</small>' : "";
      return `<div class="kpi"><div class="k">${esc(label)}</div><div class="v">${count}${small}</div></div>`;
    }).join("") +
    `<div class="kpi"><div class="k">Top 目标领域</div><div class="v" style="font-size:1rem">` +
      (top ? `${esc(top[0])} <small>${top[1]}</small>` : "—") +
    `</div></div>`
  );

}

export function renderOverview() {
  const list = currentPool();
  const n = list.length;
  const topicRows = aggregateTopic(list, store.topics);
  document.getElementById("topic-hint").textContent =
    `对「${srcLabel()}」内嵌作品按复筛类别计数（含不符合；分母为全部作品）。分母 N=${n}。`;
  renderBarRows(document.getElementById("topic-bars"), topicRows, { den: n, kind: "topic" });
  renderCompareHeatmap(document.getElementById("compare-bars"));
  renderKpis(list);
}
