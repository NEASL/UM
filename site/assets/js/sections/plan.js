// Section #plan: goals, the long run chart, the months and a normal week.
import { h, s } from "../lib/dom.js";
import { currentPlanMonth } from "../lib/time.js";

const short = (month) => month.slice(0, 3);

function drawChart(box, months, now) {
  const width = Math.max(280, Math.round(box.getBoundingClientRect().width));
  const height = 220;
  const pad = { left: 30, right: 4, top: 26, bottom: 28 };
  const max = 45;
  const slot = (width - pad.left - pad.right) / months.length;
  const y = (km) => pad.top + (height - pad.top - pad.bottom) * (1 - km / max);
  const svg = s("svg", { viewBox: `0 0 ${width} ${height}`, width, height, role: "img",
    "aria-label": `Longest run per month: ${months.map((m) => `${m.month} ${m.long_run_km} km`).join(", ")}.` });
  for (const km of [0, 10, 20, 30, 40]) {
    svg.append(s("line", { class: "grid", x1: pad.left, x2: width - pad.right, y1: y(km), y2: y(km) }));
    svg.append(s("text", { x: pad.left - 8, y: y(km) + 4, "text-anchor": "end", text: km }));
  }
  months.forEach((m, i) => {
    const isRace = i === months.length - 1;
    const isNow = m === now;
    const bw = Math.min(56, slot * 0.62);
    const x = pad.left + slot * i + (slot - bw) / 2;
    const cls = isRace ? "bar race" : isNow ? "bar now" : "bar";
    svg.append(s("rect", { class: cls, x, y: y(m.long_run_km), width: bw, height: y(0) - y(m.long_run_km), rx: 6 }));
    svg.append(s("text", { class: isNow ? "value now" : "value", x: x + bw / 2, y: y(m.long_run_km) - 8, "text-anchor": "middle",
      text: isRace ? "Race" : m.long_run_km }));
    svg.append(s("text", { x: x + bw / 2, y: height - 6, "text-anchor": "middle", text: short(m.month) }));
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
      h("span", { class: "goal-pace", text: `${g.pace} per km` }))));

  const box = document.getElementById("plan-chart");
  drawChart(box, plan.months, now);
  let lastWidth = 0;
  new ResizeObserver(([entry]) => {
    const w = Math.round(entry.contentRect.width);
    if (Math.abs(w - lastWidth) > 8) { lastWidth = w; drawChart(box, plan.months, now); }
  }).observe(box);

  document.getElementById("plan-months").replaceChildren(...plan.months.map((m) =>
    h("li", { class: m === now ? "month now" : "month" },
      h("div", {},
        h("span", { class: "month-name", text: m.month }),
        h("span", { class: "month-phase", text: m === now ? `${m.phase} · now` : m.phase })),
      h("div", {},
        h("p", { class: "month-goal", text: m.goal }),
        h("span", { class: "month-km", text: m.month === plan.months.at(-1).month ? "Race: 42.195 km"
          : m.long_run_km ? `Longest run: ${m.long_run_km} km` : "No runs yet" })))));

  document.getElementById("plan-week").replaceChildren(...plan.week.map((w) =>
    h("li", {}, h("strong", { text: `${w.title}. ` }), w.text)));
}
