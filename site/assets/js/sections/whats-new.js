// Section #whats-new: the last five changes from data/changelog.json, newest first.
import { row } from "../lib/dom.js";
import { plural } from "../lib/time.js";

export function renderWhatsNew({ changelog }) {
  const latest = [...changelog].sort((a, b) => b.n - a.n).slice(0, 5);
  document.getElementById("whats-new-list").replaceChildren(...latest.map((entry) =>
    row({ title: entry.title, note: `${plural(entry.weeks_to_go, "week")} to go`, href: entry.link })));
}
