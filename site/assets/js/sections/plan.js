// Section #plan: goals, the long run chart, the months and a normal week.
import { h, row, s } from "../lib/dom.js";
import { currentPlanMonth } from "../lib/time.js";

const short = (month) => month.slice(0, 3);

// A bar with round top corners, from the base line up to y.
function barPath(x, y, width, base, radius) {
  const r = Math.min(radius, width / 2, base - y);
  return `M${x} ${base}V${y + r}a${r} ${r} 0 0 1 ${r} ${-r}h${width - 2 * r}a${r} ${r} 0 0 1 ${r} ${r}V${base}Z`;
}

// The width to draw at. A chart in a hidden view has no width yet: then use the width of the column.
function widthOf(box) {
  const own = box.getBoundingClientRect().width;
  if (own > 0) return own;
  const main = box.closest("main");
  const style = getComputedStyle(main);
  return main.clientWidth - parseFloat(style.paddingLeft) - parseFloat(style.paddingRight);
}

// Bars for the longest run of each month. No grid: one base line, the value above each bar.
function drawChart(box, months, current) {
  const width = Math.max(260, Math.round(widthOf(box)));
  const height = 200;
  const top = 24;
  const base = height - 28;
  const max = Math.max(...months.map((m) => m.long_run_km));
  const y = (km) => base - (base - top) * (km / max);
  const slot = width / months.length;
  const bw = Math.min(48, slot * 0.6);
  const svg = s("svg", { viewBox: `0 0 ${width} ${height}`, width, height, role: "img",
    "aria-label": `Longest run per month: ${months.map((m) => `${m.month} ${m.long_run_km} km`).join(", ")}.` });
  svg.append(s("line", { class: "base", x1: 0, x2: width, y1: base + 0.5, y2: base + 0.5 }));
  months.forEach((m, i) => {
    const isRace = i === months.length - 1;
    const now = m === current ? " now" : "";
    const x = slot * i + (slot - bw) / 2;
    const yTop = y(m.long_run_km);
    if (m.long_run_km > 0) {
      svg.append(s("path", { class: isRace ? "bar race" : `bar${now}`, d: barPath(x, yTop, bw, base, 6) }));
    }
    svg.append(s("text", { class: `value${now}`, x: x + bw / 2, y: yTop - 8, "text-anchor": "middle",
      text: isRace ? "Race" : m.long_run_km }));
    svg.append(s("text", { class: `label${now}`, x: x + bw / 2, y: height - 6, "text-anchor": "middle",
      text: short(m.month) }));
  });
  box.replaceChildren(svg);
}

export function renderPlan({ plan, race }) {
  const date = race.facts.find((f) => f.id === "date").value;
  const now = currentPlanMonth(plan.months, date);

  document.getElementById("plan-goals").replaceChildren(...plan.goals.map((g, i) =>
    h("div", { class: i === 0 ? "goal main" : "goal" },
      h("span", { class: "goal-label", text: g.label }),
      h("span", { class: "goal-time", text: g.time }),
      h("span", { class: "goal-pace", text: `${g.pace} per km` }),
      g.note ? h("span", { class: "goal-note", text: g.note }) : null)));

  const box = document.getElementById("plan-chart");
  drawChart(box, plan.months, now);
  let lastWidth = 0;
  new ResizeObserver(([entry]) => {
    const w = Math.round(entry.contentRect.width);
    if (Math.abs(w - lastWidth) > 8) { lastWidth = w; drawChart(box, plan.months, now); }
  }).observe(box);

  const last = plan.months.at(-1);
  document.getElementById("plan-months").replaceChildren(...plan.months.map((m) =>
    h("li", { class: m === now ? "month now" : "month" },
      h("p", { class: "month-head" },
        h("span", { class: "month-name", text: m.month }),
        h("span", { class: "month-phase", text: m.phase }),
        m === now ? h("span", { class: "badge", text: "Now" }) : null),
      h("p", { class: "month-goal", text: m.goal }),
      h("p", { class: "month-km", text: m === last ? "Race: 42.195 km"
        : m.long_run_km ? `Longest run: ${m.long_run_km} km` : "No runs yet" }))));

  document.getElementById("plan-week").replaceChildren(...plan.week.map((w) => row({ title: w.title, note: w.text })));
}
