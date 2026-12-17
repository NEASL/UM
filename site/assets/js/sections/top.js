// Section #top: the countdown and the "This week" card.
import { amsterdamToUtc, currentPlanMonth, daysToRace, plural, weeksToGo } from "../lib/time.js";
import { tickList } from "../lib/ticks.js";

const byId = (id) => document.getElementById(id);

function fact(race, id) {
  return race.facts.find((f) => f.id === id);
}

function clockText(ms) {
  if (ms <= 0) return "The race has started";
  const minutes = Math.floor(ms / 60000);
  const d = Math.floor(minutes / 1440);
  const h = Math.floor((minutes % 1440) / 60);
  const m = minutes % 60;
  return `${plural(d, "day")} ${h} h ${String(m).padStart(2, "0")} min`;
}

export function renderTop({ race, plan }) {
  const date = fact(race, "date").value;
  const start = fact(race, "start");
  const days = daysToRace(date);
  const month = currentPlanMonth(plan.months, date);

  if (days > 0) {
    byId("top-days").textContent = days;
    byId("top-weeks").textContent = days % 7 === 0
      ? plural(weeksToGo(days), "week")
      : `${plural(weeksToGo(days), "week")} and ${plural(days % 7, "day")}`;
  } else {
    byId("top-days").textContent = days === 0 ? "Today" : "Done";
    byId("top-weeks").textContent = days === 0 ? "Race day" : "The race is over. Well done.";
  }
  byId("top-phase").textContent = `Today · ${month.month} · ${month.phase}`;

  const startAt = amsterdamToUtc(date, start.value);
  const tick = () => { byId("top-clock").textContent = clockText(startAt - Date.now()); };
  tick();
  setInterval(tick, 30000);
  byId("top-start-note").textContent = start.status === "confirmed"
    ? `Start at ${start.text}, Amsterdam time.`
    : `Start at ${start.text}, Amsterdam time. ${start.note}`;

  byId("top-week-badge").textContent = days > 0 ? `${plural(weeksToGo(days), "week")} to go` : "Race";
  byId("top-goal").textContent = `${month.month} goal: ${month.goal}`;
  const items = plan.week.map((w, i) => ({ id: String(i), title: w.title, text: w.text }));
  tickList(byId("top-ticks"), items, `week-${weeksToGo(days)}`);
}
