import { loadJson } from "./utils.js";

/**
 * @typedef {{
 *   id: string,
 *   src: string,
 *   title: string,
 *   desc?: string,
 *   topic?: string,
 *   topic_conf?: string,
 *   event_theme?: string,
 *   tracks?: string[],
 *   cover?: string,
 *   url?: string,
 *   award?: string,
 *   author?: string,
 *   team?: string,
 *   video?: string
 * }} Work
 *
 * @typedef {{
 *   id: string,
 *   label: string,
 *   short: string,
 *   color: string,
 *   file: string,
 *   chipClass: string,
 *   chipLabel: string,
 *   note?: string | null
 * }} SourceMeta
 *
 * @typedef {{ name: string, meta: string, blurb: string, why: string }} EventCard
 */

/** @type {{
 *   src: string,
 *   chartFilter: null | { kind: string, value: string },
 *   topics: string[],
 *   topicColor: Record<string, string>,
 *   sources: SourceMeta[],
 *   sourceMap: Record<string, SourceMeta>,
 *   worksBySrc: Record<string, Work[]>,
 *   events: EventCard[],
 *   meta: Record<string, any>
 * }} */
export const store = {
  src: "both",
  chartFilter: null,
  compareMetric: "share",
  topics: [],
  topicColor: {},
  sources: [],
  sourceMap: {},
  worksBySrc: {},
  events: [],
  meta: {},
};

/** @param {string} [base="./data/"] */
export async function initStore(base = "./data/") {
  const root = base.endsWith("/") ? base : base + "/";
  const [topics, sources, events, meta] = await Promise.all([
    loadJson(root + "topics.json"),
    loadJson(root + "sources.json"),
    loadJson(root + "events.json"),
    loadJson(root + "meta.json"),
  ]);

  store.topics = topics;
  store.sources = sources;
  store.events = events;
  store.meta = meta;
  store.sourceMap = Object.fromEntries(sources.map((s) => [s.id, s]));
  store.topicColor = {};
  topics.forEach((t, i) => { store.topicColor[t] = "t" + (i % 15); });

  const loaded = await Promise.all(
    sources.map(async (s) => {
      const works = await loadJson(root + s.file);
      return [s.id, works];
    })
  );
  store.worksBySrc = Object.fromEntries(loaded);
  return store;
}

/** @returns {Work[]} */
export function currentPool() {
  if (store.src !== "both" && store.worksBySrc[store.src]) {
    return store.worksBySrc[store.src].slice();
  }
  return store.sources.flatMap((s) => store.worksBySrc[s.id] || []);
}

export function srcLabel() {
  if (store.src === "both") return "全部赛事";
  return (store.sourceMap[store.src] || {}).label || store.src;
}

/** @returns {string} */
export function poolBadgeText() {
  return store.sources.map((s) => {
    const n = (store.worksBySrc[s.id] || []).length;
    if (s.id === "pcgai") return `PCG获奖 ${n}`;
    if (s.id === "zh") return `知乎 ${n}`;
    return `${s.short} ${n}`;
  }).join(" · ");
}
