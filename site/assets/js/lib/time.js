// All time logic for the page lives here.
// Rule: count days between dates in UTC, never in local clock time. Summer time starts
// between now and race day, so local clock maths can be one hour off.

export const TIME_ZONE = "Europe/Amsterdam";
const DAY = 86400000;
const MONTHS = ["January", "February", "March", "April", "May", "June", "July",
  "August", "September", "October", "November", "December"];

// Today's date in Amsterdam, as UTC midnight of that date. The year, month and day are read as
// separate parts, so the result never depends on how a language writes a date.
export function amsterdamToday(now = new Date()) {
  const parts = new Intl.DateTimeFormat("en", {
    timeZone: TIME_ZONE, year: "numeric", month: "numeric", day: "numeric",
  }).formatToParts(now);
  const part = (type) => Number(parts.find((p) => p.type === type).value);
  return Date.UTC(part("year"), part("month") - 1, part("day"));
}

// Calendar days from today (Amsterdam) to the race date "YYYY-MM-DD".
export function daysToRace(raceDate, now = new Date()) {
  const [y, m, d] = raceDate.split("-").map(Number);
  return Math.round((Date.UTC(y, m - 1, d) - amsterdamToday(now)) / DAY);
}

// Full weeks to go. The race is on a Sunday, so each "week to go" runs Monday to Sunday.
export function weeksToGo(days) {
  return Math.floor(days / 7);
}

// The plan month that matches today. Before the plan: the first month. After: the last.
export function currentPlanMonth(months, raceDate, now = new Date()) {
  const [raceYear, raceMonth] = raceDate.split("-").map(Number);
  const today = new Date(amsterdamToday(now));
  const todayKey = today.getUTCFullYear() * 12 + today.getUTCMonth();
  const keyOf = (name) => {
    const n = MONTHS.indexOf(name) + 1;
    const year = n > raceMonth ? raceYear - 1 : raceYear;
    return year * 12 + (n - 1);
  };
  let match = months[0];
  for (const entry of months) {
    if (keyOf(entry.month) <= todayKey) match = entry;
  }
  return match;
}

export function plural(n, word) {
  return `${n} ${word}${n === 1 ? "" : "s"}`;
}
