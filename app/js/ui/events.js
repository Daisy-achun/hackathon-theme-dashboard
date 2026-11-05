import { store } from "../store.js";
import { esc } from "../utils.js";

export function renderEvents() {
  document.getElementById("event-cards").innerHTML = store.events.map((e) =>
    `<div class="ev-card">` +
      `<h4>${esc(e.name)}</h4>` +
      `<div class="meta">${esc(e.meta)}</div>` +
      `<p class="blurb">${esc(e.blurb)}</p>` +
      `<div class="why">${esc(e.why)}</div>` +
    `</div>`
  ).join("");
}
