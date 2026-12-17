// Section #whats-new: the last five changes from data/changelog.json, newest first.
import { h } from "../lib/dom.js";
import { plural } from "../lib/time.js";

export function renderWhatsNew({ changelog }) {
  const latest = [...changelog].sort((a, b) => b.n - a.n).slice(0, 5);
  document.getElementById("whats-new-list").replaceChildren(...latest.map((entry) =>
    h("li", {},
      h("span", { class: "news-n", text: `#${entry.n}` }),
      h("span", {},
        h("a", { href: entry.link, text: entry.title }),
        h("span", { class: "news-when", text: `${plural(entry.weeks_to_go, "week")} to go` })))));
}
