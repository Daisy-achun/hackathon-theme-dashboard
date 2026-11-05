import { store } from "../store.js";
import { esc, pct } from "../utils.js";

/**
 * @param {HTMLElement} el
 * @param {[string, number][]} rows
 * @param {{ max?: number, den?: number, limit?: number, kind?: string, cls?: string }} [opts]
 */
export function renderBarRows(el, rows, opts = {}) {
  if (!rows.length) {
    el.innerHTML = '<p class="hint">无数据</p>';
    return;
  }
  const max = opts.max || rows[0][1] || 1;
  const den = opts.den;
  const limit = opts.limit || rows.length;
  const kind = opts.kind || "";
  const show = rows.slice(0, limit);

  el.innerHTML = show.map(([label, count]) => {
    const w = Math.max(2, (100 * count) / max);
    const meta = den ? `<b>${count}</b> · ${pct(count, den)}` : `<b>${count}</b>`;
    const active = store.chartFilter && store.chartFilter.kind === kind && store.chartFilter.value === label
      ? " active" : "";
    const clickable = kind
      ? ` data-kind="${esc(kind)}" data-value="${esc(label)}" role="button" tabindex="0" title="点击查看对应作品"`
      : "";
    const fillCls = (kind === "topic" && store.topicColor[label])
      ? store.topicColor[label]
      : (opts.cls || "");
    return `<div class="bar-row${active}"${clickable}>` +
      `<div class="bar-label" title="${esc(label)}">${esc(label)}</div>` +
      `<div class="bar-track"><div class="bar-fill ${fillCls}" style="width:${w.toFixed(2)}%"></div></div>` +
      `<div class="bar-meta">${meta}</div></div>`;
  }).join("") + (kind ? '<p class="limit-note">点击条形可跳转原帖浏览对应作品</p>' : "");
}
