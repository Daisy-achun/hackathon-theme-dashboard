/**
 * @param {import('./store.js').Work[]} list
 * @param {string[]} topicOrder
 * @returns {[string, number][]}
 */
export function aggregateTopic(list, topicOrder) {
  const counts = Object.create(null);
  topicOrder.forEach((t) => { counts[t] = 0; });
  list.forEach((p) => {
    const t = p.topic || "";
    if (!t) return;
    counts[t] = (counts[t] || 0) + 1;
  });
  return Object.keys(counts)
    .map((k) => /** @type {[string, number]} */ ([k, counts[k]]))
    .filter((r) => r[1] > 0)
    .sort((a, b) => b[1] - a[1] || topicOrder.indexOf(a[0]) - topicOrder.indexOf(b[0]));
}

/**
 * @param {import('./store.js').Work[]} list
 * @param {"event_theme" | "tracks"} key
 * @returns {[string, number][]}
 */
export function aggregateField(list, key) {
  const counts = Object.create(null);
  list.forEach((p) => {
    let arr;
    if (key === "event_theme") arr = p.event_theme ? [p.event_theme] : [];
    else arr = p.tracks || [];
    arr.forEach((t) => {
      if (!t || t === "NO TRACK") return;
      counts[t] = (counts[t] || 0) + 1;
    });
  });
  return Object.keys(counts)
    .map((k) => /** @type {[string, number]} */ ([k, counts[k]]))
    .sort((a, b) => b[1] - a[1]);
}
