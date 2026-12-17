// All time logic for the page lives here.
// Rule: compare moments in UTC, never in local clock time. Summer time starts
// between now and race day, so local clock maths would be one hour off.

export const TIME_ZONE = "Europe/Amsterdam";
const DAY = 86400000;
const MONTHS = ["January", "February", "March", "April", "May", "June", "July",
  "August", "September", "October", "November", "December"];

// Today's date in Amsterdam, as UTC midnight of that date.
export function amsterdamToday(now = new Date()) {
  const [y, m, d] = new Intl.DateTimeFormat("en-CA", { timeZone: TIME_ZONE })
    .format(now).split("-").map(Number);
  return Date.UTC(y, m - 1, d);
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

// How far Amsterdam clock time is ahead of UTC at a given moment, in ms.
function offsetAt(utcMs) {
  const parts = Object.fromEntries(new Intl.DateTimeFormat("en-GB", {
    timeZone: TIME_ZONE, hourCycle: "h23", year: "numeric", month: "2-digit", day: "2-digit",
    hour: "2-digit", minute: "2-digit", second: "2-digit",
  }).formatToParts(new Date(utcMs)).map((p) => [p.type, p.value]));
  const asUtc = Date.UTC(+parts.year, +parts.month - 1, +parts.day, +parts.hour, +parts.minute, +parts.second);
  return asUtc - utcMs;
}

// The UTC moment of an Amsterdam clock time, for example ("2027-05-23", "10:30").
export function amsterdamToUtc(date, time) {
  const [y, m, d] = date.split("-").map(Number);
  const [hh, mm] = time.split(":").map(Number);
  const guess = Date.UTC(y, m - 1, d, hh, mm);
  return guess - offsetAt(guess - offsetAt(guess));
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
