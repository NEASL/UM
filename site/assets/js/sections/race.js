// Section #race: race facts from data/race.json. A fact that is not confirmed says so.
import { h } from "../lib/dom.js";

export function renderRace({ race }) {
  document.getElementById("race-facts").replaceChildren(...race.facts.map((f) =>
    h("div", { class: "fact" },
      h("dt", {},
        h("span", { text: f.label }),
        f.status === "confirmed" ? null : h("span", { class: "badge warn", text: "Not confirmed" })),
      h("dd", {}, f.text, f.note ? h("span", { class: "fact-note", text: f.note }) : null))));
}
