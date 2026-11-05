#!/usr/bin/env python3
"""把 app/ 模块化看板打包成根目录 theme_dashboard.html（可 file:// 打开）。

用法:
  python3 scripts/build_bundle.py
"""
from __future__ import annotations

import json
import re
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
APP = ROOT / "app"
OUT = ROOT / "theme_dashboard.html"


def read(path: Path) -> str:
    return path.read_text(encoding="utf-8")


def css_bundle() -> str:
    parts = [
        read(APP / "css" / "tokens.css"),
        read(APP / "css" / "base.css"),
        read(APP / "css" / "components.css"),
    ]
    return "\n".join(parts)


def data_globals() -> str:
    topics = json.loads(read(APP / "data" / "topics.json"))
    sources = json.loads(read(APP / "data" / "sources.json"))
    events = json.loads(read(APP / "data" / "events.json"))
    meta = json.loads(read(APP / "data" / "meta.json"))
    works = {}
    for s in sources:
        works[s["id"]] = json.loads(read(APP / "data" / s["file"]))
        # bundle 在仓库根目录打开：封面 assets/ → app/assets/
        for w in works[s["id"]]:
            c = w.get("cover") or ""
            if c.startswith("assets/"):
                w["cover"] = "app/" + c

    lines = [
        "window.__DASHBOARD_BOOT__ = " + json.dumps({
            "topics": topics,
            "sources": sources,
            "events": events,
            "meta": meta,
            "worksBySrc": works,
        }, ensure_ascii=False) + ";",
    ]
    return "\n".join(lines)


def js_bundle() -> str:
    """轻量 IIFE：复用与模块版相同的运行时语义，不依赖 ES module / fetch。"""
    boot = data_globals()
    runtime = r'''
(function () {
  const BOOT = window.__DASHBOARD_BOOT__;
  const store = {
    src: "both",
    chartFilter: null,
    compareMetric: "share",
    topics: BOOT.topics,
    topicColor: {},
    sources: BOOT.sources,
    sourceMap: Object.fromEntries(BOOT.sources.map(function (s) { return [s.id, s]; })),
    worksBySrc: BOOT.worksBySrc,
    events: BOOT.events,
    meta: BOOT.meta
  };
  store.topics.forEach(function (t, i) { store.topicColor[t] = "t" + (i % 15); });

  function esc(s) {
    return String(s == null ? "" : s)
      .replace(/&/g, "&amp;").replace(/</g, "&lt;")
      .replace(/>/g, "&gt;").replace(/"/g, "&quot;");
  }
  function pct(n, d) {
    if (!d) return "0%";
    return ((100 * n) / d).toFixed(1) + "%";
  }
  function currentPool() {
    if (store.src !== "both" && store.worksBySrc[store.src]) return store.worksBySrc[store.src].slice();
    return store.sources.reduce(function (acc, s) { return acc.concat(store.worksBySrc[s.id] || []); }, []);
  }
  function srcLabel() {
    if (store.src === "both") return "全部赛事";
    return (store.sourceMap[store.src] || {}).label || store.src;
  }
  function poolBadgeText() {
    return store.sources.map(function (s) {
      var n = (store.worksBySrc[s.id] || []).length;
      if (s.id === "pcgai") return "PCG获奖 " + n;
      if (s.id === "zh") return "知乎 " + n;
      return s.short + " " + n;
    }).join(" · ");
  }
  function aggregateTopic(list) {
    var counts = {};
    store.topics.forEach(function (t) { counts[t] = 0; });
    list.forEach(function (p) {
      var t = p.topic || "";
      if (!t) return;
      counts[t] = (counts[t] || 0) + 1;
    });
    return Object.keys(counts).map(function (k) { return [k, counts[k]]; })
      .filter(function (r) { return r[1] > 0; })
      .sort(function (a, b) { return b[1] - a[1] || store.topics.indexOf(a[0]) - store.topics.indexOf(b[0]); });
  }
  function renderBarRows(el, rows, opts) {
    opts = opts || {};
    if (!rows.length) { el.innerHTML = '<p class="hint">无数据</p>'; return; }
    var max = opts.max || rows[0][1] || 1;
    var den = opts.den, limit = opts.limit || rows.length, kind = opts.kind || "";
    var show = rows.slice(0, limit);
    el.innerHTML = show.map(function (r) {
      var label = r[0], count = r[1];
      var w = Math.max(2, (100 * count) / max);
      var meta = den ? "<b>" + count + "</b> · " + pct(count, den) : "<b>" + count + "</b>";
      var active = store.chartFilter && store.chartFilter.kind === kind && store.chartFilter.value === label ? " active" : "";
      var clickable = kind ? ' data-kind="' + esc(kind) + '" data-value="' + esc(label) + '" role="button" tabindex="0" title="点击查看对应作品"' : "";
      var fillCls = (kind === "topic" && store.topicColor[label]) ? store.topicColor[label] : (opts.cls || "");
      return '<div class="bar-row' + active + '"' + clickable + '>' +
        '<div class="bar-label" title="' + esc(label) + '">' + esc(label) + '</div>' +
        '<div class="bar-track"><div class="bar-fill ' + fillCls + '" style="width:' + w.toFixed(2) + '%"></div></div>' +
        '<div class="bar-meta">' + meta + '</div></div>';
    }).join("") + (kind ? '<p class="limit-note">点击条形可跳转原帖浏览对应作品</p>' : "");
  }
  function setSeg(containerId, src) {
    document.querySelectorAll("#" + containerId + " button").forEach(function (btn) {
      btn.classList.toggle("active", btn.getAttribute("data-src") === src);
    });
  }
  function mountSourceSegments() {
    var html = '<button type="button" data-src="both" class="active">全部赛事</button>' +
      store.sources.map(function (s) {
        var note = s.id === "pcgai" ? '<span class="note-pill">获奖12</span>' : "";
        var label = s.id === "pcgai" ? "腾讯PCG" : s.label;
        return '<button type="button" data-src="' + esc(s.id) + '">' + esc(label) + note + "</button>";
      }).join("");
    ["src-seg", "browse-src-seg"].forEach(function (id) {
      var el = document.getElementById(id);
      if (el) el.innerHTML = html;
    });
  }
  function renderKpis(list) {
    var n = list.length;
    var rows = aggregateTopic(list);
    var top = rows[0];
    var high = list.filter(function (p) { return p.topic_conf === "high"; }).length;
    var low = list.filter(function (p) { return p.topic_conf === "low"; }).length;
    document.getElementById("overview-kpis").innerHTML =
      '<div class="kpi"><div class="k">当前 N</div><div class="v">' + n + ' <small>作品</small></div></div>' +
      store.sources.map(function (s) {
        var count = list.filter(function (p) { return p.src === s.id; }).length;
        var label = s.id === "zh" ? "知乎" : s.id === "pcgai" ? "腾讯PCG" : s.label;
        var small = s.id === "pcgai" ? ' <small>获奖</small>' : "";
        return '<div class="kpi"><div class="k">' + esc(label) + '</div><div class="v">' + count + small + "</div></div>";
      }).join("") +
      '<div class="kpi"><div class="k">Top 主题</div><div class="v" style="font-size:1rem">' +
        (top ? esc(top[0]) + " <small>" + top[1] + "</small>" : "—") + "</div></div>";
    document.getElementById("src-badge").textContent = "当前：" + srcLabel() + " · N=" + n;
    document.getElementById("conf-badge").textContent = "置信 high " + high + " · low " + low;
  }
  function heatBg(t) {
    var x = Math.max(0, Math.min(1, t));
    var stops = [[255,255,255],[219,234,254],[147,197,253],[59,130,246],[29,78,216],[30,58,138]];
    var pos = x * (stops.length - 1);
    var i = Math.min(stops.length - 2, Math.floor(pos));
    var f = pos - i;
    var a = stops[i], b = stops[i + 1];
    return "rgb(" + a.map(function (v, k) { return Math.round(v + (b[k] - v) * f); }).join(",") + ")";
  }
  function heatText(t) { return t >= 0.45 ? "#fff" : "#0f172a"; }
  function sourceFullName(s) {
    if (s.id === "ax") return s.label;
    if (s.id === "hm") return s.label;
    if (s.id === "zh") return "知乎黑客松";
    if (s.id === "pcgai") return "腾讯PCG校园AI产品创意大赛";
    return s.label || s.short || s.id;
  }
  /* Heatmap renderer inserted from app/js/ui/heatmap.js below. */
  function renderOverview() {
    var list = currentPool();
    var n = list.length;
    document.getElementById("topic-hint").textContent =
      "对「" + srcLabel() + "」内嵌作品按 LLM topic 现场计数（互斥）。分母 N=" + n + "。";
    renderBarRows(document.getElementById("topic-bars"), aggregateTopic(list), { den: n, kind: "topic" });
    renderCompareHeatmap(document.getElementById("compare-bars"));
    renderKpis(list);
  }
  function updateChartChip() {
    var chip = document.getElementById("chart-filter-chip");
    var text = document.getElementById("chart-filter-text");
    var f = store.chartFilter;
    if (!f) { chip.classList.remove("show"); text.textContent = ""; return; }
    text.textContent = "按主题筛选 · 「" + f.value + "」";
    chip.classList.add("show");
  }
  function clearChartFilter(rerender) {
    store.chartFilter = null;
    var q = document.getElementById("q");
    var topicSel = document.getElementById("topic-filter");
    if (q) q.value = "";
    if (topicSel) topicSel.value = "";
    updateChartChip();
    if (rerender !== false) { renderOverview(); renderBrowse(); }
  }
  function applyChartFilter(kind, value) {
    if (kind !== "topic") return;
    store.chartFilter = { kind: kind, value: value };
    var q = document.getElementById("q");
    var topicSel = document.getElementById("topic-filter");
    if (q) q.value = "";
    if (topicSel) topicSel.value = value;
    updateChartChip();
    showTab("browse");
    renderOverview();
    document.getElementById("topic-filter").value = value;
    renderBrowse();
    var grid = document.getElementById("work-grid");
    if (grid) grid.scrollIntoView({ behavior: "smooth", block: "start" });
  }
  function fillFilters(list) {
    var topicSel = document.getElementById("topic-filter");
    var cur = topicSel.value;
    var present = {};
    list.forEach(function (p) { if (p.topic) present[p.topic] = 1; });
    var keys = store.topics.filter(function (t) { return present[t]; });
    topicSel.innerHTML = '<option value="">全部主题</option>' +
      keys.map(function (t) { return '<option value="' + esc(t) + '">' + esc(t) + "</option>"; }).join("");
    if (cur && present[cur]) topicSel.value = cur;
    if (store.chartFilter && store.chartFilter.kind === "topic") topicSel.value = store.chartFilter.value;
  }
  function srcChip(p) {
    var meta = store.sourceMap[p.src];
    if (!meta) return '<span class="chip src">赛事</span>';
    return '<span class="chip ' + meta.chipClass + '">' + esc(meta.chipLabel) + "</span>";
  }
  function renderBrowse() {
    var list = currentPool();
    fillFilters(list);
    updateChartChip();
    document.getElementById("total-n").textContent = list.length;
    var q = (document.getElementById("q").value || "").trim().toLowerCase();
    var topicF = document.getElementById("topic-filter").value;
    var filtered = list.filter(function (p) {
      if (topicF && p.topic !== topicF) return false;
      if (!q) return true;
      var hay = [p.title, p.desc, p.topic, p.event_theme, (p.tracks || []).join(" "), p.award, p.author].join(" ").toLowerCase();
      return hay.indexOf(q) >= 0;
    });
    document.getElementById("shown-n").textContent = filtered.length;
    var grid = document.getElementById("work-grid");
    var empty = document.getElementById("browse-empty");
    if (!filtered.length) { grid.hidden = true; empty.hidden = false; return; }
    empty.hidden = true; grid.hidden = false;
    grid.innerHTML = filtered.map(function (p) {
      var img = p.cover
        ? '<img src="' + esc(p.cover) + '" alt="" loading="lazy" referrerpolicy="no-referrer" onerror="this.parentNode.innerHTML=\'<span>暂无封面</span>\'"/>'
        : "<span>暂无封面</span>";
      var topicChip = p.topic ? '<span class="chip theme">主题·' + esc(p.topic) + "</span>" : "";
      var confChip = p.topic_conf === "low" ? '<span class="chip conf-low">置信·低</span>'
        : (p.topic_conf === "mid" ? '<span class="chip conf-mid">置信·中</span>' : "");
      var extra = [];
      if (p.award) extra.push('<span class="chip">' + esc(p.award) + "</span>");
      if (p.event_theme) extra.push('<span class="chip">官方·' + esc(p.event_theme) + "</span>");
      (p.tracks || []).slice(0, 3).forEach(function (t) {
        if (!t || t === "NO TRACK" || t === p.event_theme) return;
        extra.push('<span class="chip">' + esc(t) + "</span>");
      });
      var chips = srcChip(p) + topicChip + confChip + extra.slice(0, 4).join("");
      var link = p.url
        ? '<a class="work-link" href="' + esc(p.url) + '" target="_blank" rel="noopener">打开原帖 →</a>'
        : '<span class="work-link" style="color:var(--mute)">无原链接</span>';
      return '<article class="work-card"><div class="work-cover">' + img + '</div><div class="work-body"><h4>' +
        esc(p.title) + '</h4><p class="desc">' + esc(p.desc || "（无简介）") + '</p><div class="chips">' +
        chips + "</div>" + link + "</div></article>";
    }).join("");
  }
  function renderEvents() {
    document.getElementById("event-cards").innerHTML = store.events.map(function (e) {
      return '<div class="ev-card"><h4>' + esc(e.name) + '</h4><div class="meta">' + esc(e.meta) +
        '</div><p class="blurb">' + esc(e.blurb) + '</p><div class="why">' + esc(e.why) + "</div></div>";
    }).join("");
  }
  function setSrc(src) {
    store.src = src;
    setSeg("src-seg", src);
    setSeg("browse-src-seg", src);
    renderOverview();
    renderBrowse();
  }
  function showTab(name) {
    document.querySelectorAll(".tab").forEach(function (el) {
      el.classList.toggle("active", el.id === "tab-" + name);
    });
    document.querySelectorAll("nav.tabs button").forEach(function (btn) {
      btn.classList.toggle("active", btn.getAttribute("data-tab") === name);
    });
  }

  mountSourceSegments();
  document.getElementById("pool-badge").textContent = poolBadgeText();
  var footer = document.querySelector("footer.page");
  if (footer) {
    footer.innerHTML = "离线单文件 · 由 scripts/build_bundle.py 从 app/ 生成 · LLM 15 类主题<br/>" +
      store.sources.map(function (s) {
        var n = (store.worksBySrc[s.id] || []).length;
        var label = s.id === "zh" ? "知乎" : s.id === "pcgai" ? "腾讯PCG获奖" : s.label;
        return label + " " + n;
      }).join(" + ");
  }
  document.getElementById("tabs").addEventListener("click", function (e) {
    var btn = e.target.closest("button[data-tab]");
    if (!btn) return;
    showTab(btn.getAttribute("data-tab"));
  });
  function bindSrc(id) {
    document.getElementById(id).addEventListener("click", function (e) {
      var btn = e.target.closest("button[data-src]");
      if (!btn) return;
      setSrc(btn.getAttribute("data-src"));
    });
  }
  document.getElementById("compare-metric").addEventListener("click", (e) => {
    const btn = e.target.closest("button[data-metric]");
    if (!btn) return;
    store.compareMetric = btn.getAttribute("data-metric");
    renderOverview();
  });

  bindSrc("src-seg");
  bindSrc("browse-src-seg");
  ["q", "topic-filter"].forEach(function (id) {
    var el = document.getElementById(id);
    el.addEventListener("input", function () {
      if (store.chartFilter) {
        var topicVal = document.getElementById("topic-filter").value;
        if (store.chartFilter.kind === "topic" && topicVal !== store.chartFilter.value) {
          store.chartFilter = null;
          updateChartChip();
          renderOverview();
        }
      }
      renderBrowse();
    });
    el.addEventListener("change", function () { el.dispatchEvent(new Event("input")); });
  });
  document.getElementById("chart-filter-clear").addEventListener("click", function () { clearChartFilter(true); });
  document.body.addEventListener("click", function (e) {
    var row = e.target.closest("[data-kind][data-value]");
    if (!row) return;
    applyChartFilter(row.getAttribute("data-kind"), row.getAttribute("data-value"));
  });
  document.body.addEventListener("keydown", function (e) {
    if (e.key !== "Enter" && e.key !== " ") return;
    var row = e.target.closest("[data-kind][data-value]");
    if (!row) return;
    e.preventDefault();
    applyChartFilter(row.getAttribute("data-kind"), row.getAttribute("data-value"));
  });
  renderEvents();
  setSrc("both");
})();
'''
    heatmap = read(APP / "js" / "ui" / "heatmap.js")
    renderer = heatmap[heatmap.index("export function renderCompareHeatmap"):].replace("export function", "function", 1)
    runtime = runtime.replace("  /* Heatmap renderer inserted from app/js/ui/heatmap.js below. */", renderer)
    return boot + "\n" + runtime


def body_html() -> str:
    html = read(APP / "index.html")
    body = re.search(r"<body>(.*)</body>", html, re.S).group(1)
    # strip module script + stylesheet irrelevant for body
    body = re.sub(r'<script type="module"[^>]*>.*?</script>', "", body, flags=re.S)
    return body.strip()


def main() -> None:
    doc = f"""<!DOCTYPE html>
<html lang="zh-CN">
<head>
<meta charset="utf-8"/>
<meta name="viewport" content="width=device-width, initial-scale=1"/>
<title>高校黑客松 · 作品主题看板</title>
<style>
{css_bundle()}
</style>
</head>
<body>
{body_html()}
<script>
{js_bundle()}
</script>
</body>
</html>
"""
    OUT.write_text(doc, encoding="utf-8")
    print(f"Wrote {OUT} ({OUT.stat().st_size:,} bytes)")


if __name__ == "__main__":
    main()
