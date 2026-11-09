import { currentPool, store } from "../store.js";
import { esc } from "../utils.js";

function updateChartChip() {
  const chip = document.getElementById("chart-filter-chip");
  const text = document.getElementById("chart-filter-text");
  const f = store.chartFilter;
  if (!f) {
    chip.classList.remove("show");
    text.textContent = "";
    return;
  }
  text.textContent = `按目标领域筛选 · 「${f.value}」`;
  chip.classList.add("show");
}

function fillFilters(list) {
  const topicSel = document.getElementById("topic-filter");
  const cur = topicSel.value;
  const present = Object.create(null);
  list.forEach((p) => { if (p.topic) present[p.topic] = 1; });
  const keys = store.topics.filter((t) => present[t]);
  topicSel.innerHTML = '<option value="">全部目标领域</option>' +
    keys.map((t) => `<option value="${esc(t)}">${esc(t)}</option>`).join("");
  if (cur && present[cur]) topicSel.value = cur;
  if (store.chartFilter && store.chartFilter.kind === "topic") {
    topicSel.value = store.chartFilter.value;
  }
}

function srcChip(p) {
  const meta = store.sourceMap[p.src];
  if (!meta) return '<span class="chip src">赛事</span>';
  return `<span class="chip ${meta.chipClass}">${esc(meta.chipLabel)}</span>`;
}

export function renderBrowse() {
  const list = currentPool();
  fillFilters(list);
  updateChartChip();
  document.getElementById("total-n").textContent = String(list.length);

  const q = (document.getElementById("q").value || "").trim().toLowerCase();
  // Ignore case, full-width forms, spacing and punctuation in mixed-language names.
  const normalize = (value) => String(value || "").normalize("NFKC").toLowerCase().replace(/[^\p{L}\p{N}]/gu, "");
  const terms = q.split(/\s+/u).map(normalize).filter(Boolean);
  const topicF = document.getElementById("topic-filter").value;
  const filtered = list.filter((p) => {
    if (topicF && p.topic !== topicF) return false;
    if (!q) return true;
    const hay = [
      p.title, p.desc, p.topic, p.event_theme, p.previous_topic, p.youth_reason, p.youth_evidence,
      (p.tracks || []).join(" "), p.award, p.author,
    ].join(" ").toLowerCase();
    return terms.every((term) => normalize(hay).includes(term));
  });

  document.getElementById("shown-n").textContent = String(filtered.length);
  const grid = document.getElementById("work-grid");
  const empty = document.getElementById("browse-empty");
  if (!filtered.length) {
    grid.innerHTML = "";
    grid.hidden = true;
    empty.hidden = false;
    return;
  }
  empty.hidden = true;
  grid.hidden = false;

  grid.innerHTML = filtered.map((p) => {
    const img = p.cover
      ? `<img src="${esc(p.cover)}" alt="" loading="lazy" referrerpolicy="no-referrer" onerror="this.parentNode.innerHTML='<span>暂无封面</span>'"/>`
      : "<span>暂无封面</span>";
    const topicChip = p.topic ? `<span class="chip theme">目标领域·${esc(p.topic)}</span>` : "";
    const confChip = p.topic_conf === "low"
      ? '<span class="chip conf-low">置信·低</span>'
      : (p.topic_conf === "mid" ? '<span class="chip conf-mid">置信·中</span>' : "");
    const extra = [];
    if (p.award) extra.push(`<span class="chip">${esc(p.award)}</span>`);
    if (p.event_theme) extra.push(`<span class="chip">官方·${esc(p.event_theme)}</span>`);
    (p.tracks || []).slice(0, 3).forEach((t) => {
      if (!t || t === "NO TRACK" || t === p.event_theme) return;
      extra.push(`<span class="chip">${esc(t)}</span>`);
    });
    const chips = srcChip(p) + topicChip + confChip + extra.slice(0, 4).join("");
    const link = p.url
      ? `<a class="work-link" href="${esc(p.url)}" target="_blank" rel="noopener">打开原帖 →</a>`
      : '<span class="work-link" style="color:var(--mute)">无原链接</span>';
    return `<article class="work-card">` +
      `<div class="work-cover">${img}</div>` +
      `<div class="work-body">` +
      `<h4>${esc(p.title)}</h4>` +
      `<p class="desc">${esc(p.desc || "（无简介）")}</p>` +
      `<div class="chips">${chips}</div>${link}` +
      `<details class="review-evidence"><summary>筛选依据</summary>` +
      `<p>${esc(p.youth_reason || "")}</p><p><strong>判定依据：</strong>${esc(p.youth_basis || "")}</p>` +
      `<blockquote>${esc(p.youth_evidence || "（缺少实质说明，待补充）")}</blockquote>` +
      `<p>原分类：${esc(p.previous_topic || "—")} · 复筛置信度：${esc(p.topic_conf || "mid")}</p></details>` +
      `</div></article>`;
  }).join("");
}

export { updateChartChip };
