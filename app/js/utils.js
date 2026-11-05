/** @param {unknown} s */
export function esc(s) {
  return String(s == null ? "" : s)
    .replace(/&/g, "&amp;")
    .replace(/</g, "&lt;")
    .replace(/>/g, "&gt;")
    .replace(/"/g, "&quot;");
}

/** @param {number} n @param {number} d */
export function pct(n, d) {
  if (!d) return "0%";
  return ((100 * n) / d).toFixed(1) + "%";
}

/** @param {string} path */
export async function loadJson(path) {
  const res = await fetch(path);
  if (!res.ok) throw new Error(`加载失败 ${path}: ${res.status}`);
  return res.json();
}

/** @param {HTMLElement | null} el @param {string} html */
export function setHtml(el, html) {
  if (el) el.innerHTML = html;
}
