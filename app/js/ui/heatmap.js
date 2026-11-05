import { aggregateTopic } from "../aggregate.js";
import { store } from "../store.js";
import { esc, pct } from "../utils.js";

/** @param {number} t 0..1 */
function heatBg(t) {
  const x = Math.max(0, Math.min(1, t));
  const stops = [
    [255, 255, 255],
    [219, 234, 254],
    [147, 197, 253],
    [59, 130, 246],
    [29, 78, 216],
    [30, 58, 138],
  ];
  const pos = x * (stops.length - 1);
  const i = Math.min(stops.length - 2, Math.floor(pos));
  const f = pos - i;
  const a = stops[i];
  const b = stops[i + 1];
  const rgb = a.map((v, k) => Math.round(v + (b[k] - v) * f));
  return `rgb(${rgb[0]}, ${rgb[1]}, ${rgb[2]})`;
}

function heatText(t) {
  return t >= 0.45 ? "#fff" : "#0f172a";
}

/** 列头写全称 */
function sourceFullName(s) {
  if (s.id === "ax") return s.label;
  if (s.id === "hm") return s.label;
  if (s.id === "zh") return "知乎校园黑客松";
  if (s.id === "pcgai") return "腾讯PCG校园AI产品创意大赛";
  return s.label || s.short || s.id;
}

/**
 * 15 目标领域 × 多赛事 热力图（行=目标领域，列=赛事全称）。
 * @param {HTMLElement} el
 */
export function renderCompareHeatmap(el) {
  const isCount = store.compareMetric === "count";
  const metricName = isCount ? "数量" : "占比";
  document.getElementById("compare-title").textContent = `赛事对照 · 目标领域${metricName}热力图`;
  document.getElementById("compare-hint").textContent = isCount
    ? "格子 = 该赛该目标领域的作品数量（项）。深蓝表示数量更多；各赛样本规模不同，腾讯PCG 纳入 5 项相关获奖作品。"
    : "格子 = 该赛符合条件作品中该目标领域占比。深蓝更高；腾讯PCG 仅纳入相关的 5 项获奖作品，占比波动大，仅供参考。";
  document.querySelectorAll("#compare-metric button").forEach((btn) => {
    const active = btn.dataset.metric === (isCount ? "count" : "share");
    btn.classList.toggle("active", active);
    btn.setAttribute("aria-pressed", String(active));
  });
  const topics = store.topics.filter((t) => t !== "不符合");
  const pools = store.sources.map((s) => ({
    id: s.id,
    name: sourceFullName(s),
    list: (store.worksBySrc[s.id] || []).filter((p) => p.topic !== "不符合"),
    n: (store.worksBySrc[s.id] || []).filter((p) => p.topic !== "不符合").length,
  }));

  const maps = pools.map((s) => {
    const m = Object.create(null);
    topics.forEach((t) => { m[t] = 0; });
    aggregateTopic(s.list, topics).forEach(([k, v]) => { m[k] = v; });
    return m;
  });

  const shares = pools.map((s, i) =>
    topics.map((t) => (maps[i][t] || 0) / (s.n || 1))
  );
  const values = isCount ? pools.map((s, i) => topics.map((t) => maps[i][t] || 0)) : shares;
  const maxValue = Math.max(0.01, ...values.flat());

  const activeTopic = store.chartFilter && store.chartFilter.kind === "topic"
    ? store.chartFilter.value
    : null;

  const head = pools.map((s) =>
    `<th scope="col" class="hm-col" title="${esc(s.name)}（N=${s.n}）">` +
      `<span class="hm-col-name">${esc(s.name)}</span>` +
      `<span class="hm-col-n">N=${s.n}</span>` +
    `</th>`
  ).join("");

  const body = topics.map((t, j) => {
    const active = activeTopic === t ? " is-active-row" : "";
    const cells = pools.map((s, i) => {
      const count = maps[i][t] || 0;
      const share = shares[i][j];
      const intensity = values[i][j] / maxValue;
      const cellActive = activeTopic === t ? " is-active" : "";
      const label = isCount ? `${count} 项` : pct(count, s.n);
      return `<td class="hm-cell${cellActive}"` +
        ` data-kind="topic" data-value="${esc(t)}"` +
        ` role="button" tabindex="0"` +
        ` title="${esc(t)} · ${esc(s.name)}：${count} / ${s.n}（${pct(count, s.n)}）"` +
        ` style="background:${heatBg(intensity)};color:${heatText(intensity)}">` +
        `<span>${label}</span></td>`;
    }).join("");
    return `<tr class="${active.trim()}">` +
      `<th scope="row" class="hm-row" title="${esc(t)}">` +
      `<span class="hm-row-name">${esc(t)}</span>` +
      `</th>${cells}</tr>`;
  }).join("");

  const legendSteps = 6;
  const legend = Array.from({ length: legendSteps }, (_, k) => {
    const t = k / (legendSteps - 1);
    return `<span class="hm-legend-swatch" style="background:${heatBg(t)}"></span>`;
  }).join("");

  el.innerHTML =
    `<div class="hm-wrap">` +
      `<table class="hm-table hm-table--topics-rows" aria-label="多赛事目标领域${metricName}热力图">` +
        `<thead><tr><th class="hm-corner" scope="col">目标领域 \\ 赛事</th>${head}</tr></thead>` +
        `<tbody>${body}</tbody>` +
      `</table>` +
    `</div>` +
    `<div class="hm-footer">` +
      `<div class="hm-legend">` +
        `<span class="hm-legend-label">低</span>${legend}<span class="hm-legend-label">高</span>` +
        `<span class="hm-legend-note">${isCount ? "色阶按作品数量（相对矩阵最大值着色）" : "色阶按各赛内占比（相对矩阵最大值着色）"}</span>` +
      `</div>` +
      `<p class="limit-note">行 = 七个目标领域 · 列 = 各届赛事 · 点击格子可筛选对应目标领域（分母为各赛符合条件作品；腾讯PCG 仅为获奖短名单）</p>` +
    `</div>`;
}
