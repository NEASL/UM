// Section #top: the countdown, this week, and the lessons of this week.
import { row } from "../lib/dom.js";
import { currentPlanMonth, daysToRace, plural, weeksToGo } from "../lib/time.js";

const byId = (id) => document.getElementById(id);

function fact(race, id) {
  return race.facts.find((f) => f.id === id);
}

export function renderTop({ race, plan, syllabus }) {
  const date = fact(race, "date").value;
  const start = fact(race, "start");
  const days = daysToRace(date);
  const weeks = weeksToGo(days);
  const month = currentPlanMonth(plan.months, date);

  if (days > 0) {
    byId("top-days").textContent = days;
    byId("top-unit").textContent = days === 1 ? "day to go" : "days to go";
    byId("top-weeks").textContent = days % 7 === 0
      ? plural(weeks, "week")
      : `${plural(weeks, "week")} and ${plural(days % 7, "day")}`;
  } else {
    byId("top-days").textContent = days === 0 ? "Today" : "Done";
    byId("top-unit").textContent = "";
    byId("top-weeks").textContent = days === 0 ? "Race day" : "The race is over. Well done.";
  }
  byId("top-phase").textContent = `${month.month} · ${month.phase}`;
  byId("top-long").textContent = month === plan.months.at(-1) ? "Race: 42.195 km"
    : month.long_run_km ? `${month.long_run_km} km` : "No runs yet";
  byId("top-start-note").textContent = start.status === "confirmed"
    ? `Start at ${start.text}, Amsterdam time.`
    : `Start at ${start.text}, Amsterdam time. ${start.note}`;

  byId("top-goal").textContent = `${month.month}: ${month.goal}`;
  // A month can have its own week, for example December, when you learn and get ready.
  byId("top-week").replaceChildren(...(month.week || plan.week).map((w) => row({ title: w.title, note: w.text })));

  const kinds = Object.fromEntries(syllabus.kinds.map((k) => [k.id, k.title]));
  const numbered = syllabus.lessons.map((lesson, i) => ({ ...lesson, n: i + 1 }));
  // Before the first lesson is due, show the first ones. After race day, show the last ones.
  const target = Math.min(Math.max(weeks, 0), numbered[0].due_weeks_to_go);
  const thisWeek = numbered.filter((l) => l.due_weeks_to_go === target);
  byId("top-lessons").replaceChildren(...(thisWeek.length
    ? thisWeek.map((l) => {
      const ready = l.status === "live";
      const note = `Lesson ${l.n} · ${kinds[l.kind]}${ready ? "" : " · Coming soon"}`;
      return row({ title: l.title, note, href: ready ? `#${l.id}` : null });
    })
    : [row({ title: "No new lessons this week", note: "Read one you liked again." })]));
}
