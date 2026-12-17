// Section #top: the countdown and the "This week" card.
import { h } from "../lib/dom.js";
import { currentPlanMonth, daysToRace, plural, weeksToGo } from "../lib/time.js";

const byId = (id) => document.getElementById(id);

function fact(race, id) {
  return race.facts.find((f) => f.id === id);
}

function row(title, text, end) {
  return h("li", { class: "row" },
    h("span", { class: "row-text" }, h("strong", {}, title), text ? h("span", { text }) : null),
    end || null);
}

export function renderTop({ race, plan, syllabus }) {
  const date = fact(race, "date").value;
  const start = fact(race, "start");
  const days = daysToRace(date);
  const weeks = weeksToGo(days);
  const month = currentPlanMonth(plan.months, date);

  if (days > 0) {
    byId("top-days").textContent = days;
    byId("top-weeks").textContent = days % 7 === 0
      ? plural(weeks, "week")
      : `${plural(weeks, "week")} and ${plural(days % 7, "day")}`;
  } else {
    byId("top-days").textContent = days === 0 ? "Today" : "Done";
    byId("top-weeks").textContent = days === 0 ? "Race day" : "The race is over. Well done.";
  }
  byId("top-phase").textContent = `Today · ${month.month} · ${month.phase}`;
  byId("top-long").textContent = month === plan.months.at(-1) ? "Race: 42.195 km"
    : month.long_run_km ? `${month.long_run_km} km` : "No runs yet";
  byId("top-start-note").textContent = start.status === "confirmed"
    ? `Start at ${start.text}, Amsterdam time.`
    : `Start at ${start.text}, Amsterdam time. ${start.note}`;

  byId("top-week-badge").textContent = days > 0 ? `${plural(weeks, "week")} to go` : "Race";
  byId("top-goal").textContent = `${month.month}: ${month.goal}`;
  // A month can have its own week, for example December, when you learn and get ready.
  byId("top-week").replaceChildren(...(month.week || plan.week).map((w) => row(w.title, w.text)));

  const kinds = Object.fromEntries(syllabus.kinds.map((k) => [k.id, k.title]));
  const numbered = syllabus.lessons.map((lesson, i) => ({ ...lesson, n: i + 1 }));
  // Before the first lesson is due, show the first ones. After race day, show the last ones.
  const target = Math.min(Math.max(weeks, 0), numbered[0].due_weeks_to_go);
  const thisWeek = numbered.filter((l) => l.due_weeks_to_go === target);
  byId("top-lessons").replaceChildren(...(thisWeek.length ? thisWeek.map((l) => {
    const title = l.status === "live" ? h("a", { href: `#${l.id}`, text: l.title }) : l.title;
    const badge = l.status === "live"
      ? h("span", { class: "badge", text: "Ready" })
      : h("span", { class: "badge quiet", text: "Coming soon" });
    return row(title, `Lesson ${l.n} · ${kinds[l.kind]}`, badge);
  }) : [row("No new lessons this week", "Read one you liked again.")]));
}
