// Section #race: race facts from data/race.json, each marked confirmed or not.
import { h } from "../lib/dom.js";

export function renderRace({ race }) {
  document.getElementById("race-facts").replaceChildren(...race.facts.map((f) =>
    h("div", { class: "fact" },
      h("dt", {},
        h("span", { text: f.label }),
        h("span", { class: f.status === "confirmed" ? "badge" : "badge warn", text: f.status === "confirmed" ? "Confirmed" : "Not confirmed" })),
      h("dd", {}, f.text, f.note ? h("span", { class: "fact-note", text: f.note }) : null))));
}
