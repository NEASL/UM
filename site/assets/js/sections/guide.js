// Section #guide: the list of lessons (the syllabus) from data/syllabus.json.
// A ready lesson is an <article id="lesson-NN"> in index.html, and links from this list.
import { h } from "../lib/dom.js";
import { daysToRace, plural, weeksToGo } from "../lib/time.js";
import { load, save } from "../lib/store.js";
import { wireTicks } from "../lib/ticks.js";

export function renderGuide({ syllabus, race }) {
  const nowWeeks = weeksToGo(daysToRace(race.facts.find((f) => f.id === "date").value));
  const done = new Set(load("lessons-done", []));
  const live = syllabus.lessons.filter((l) => l.status === "live");

  const percent = Math.round((live.length / syllabus.lessons.length) * 100);
  document.getElementById("guide-progress").replaceChildren(
    h("span", { text: `${live.length} of ${syllabus.lessons.length} lessons ready` }),
    h("span", { class: "progress-bar", role: "img", "aria-label": `${percent} percent ready` }, h("span", { style: `width: ${percent}%` })));

  const row = (lesson, n) => {
    const number = h("span", { class: "lesson-n", text: String(n) });
    const text = h("span", {},
      lesson.status === "live"
        ? h("a", { class: "lesson-title", href: `#${lesson.id}`, text: lesson.title })
        : h("span", { class: "lesson-title", text: lesson.title }),
      h("span", { class: "lesson-learn", text: lesson.learn }));
    let end;
    if (lesson.status === "live") {
      const box = h("input", { type: "checkbox", "aria-label": `Mark ${lesson.title} as read` });
      box.checked = done.has(lesson.id);
      box.addEventListener("change", () => {
        if (box.checked) done.add(lesson.id); else done.delete(lesson.id);
        save("lessons-done", [...done]);
      });
      end = h("label", { class: "tick" }, box);
    } else if (lesson.due_weeks_to_go > nowWeeks) {
      end = h("span", { class: "badge warn", text: "Late" });
    } else {
      end = h("span", { class: "badge quiet", text: `By ${plural(lesson.due_weeks_to_go, "week")} to go` });
    }
    return h("li", { class: lesson.status === "live" ? "lesson-row" : "lesson-row planned" }, number, text, end);
  };

  let n = 0;
  document.getElementById("guide-syllabus").replaceChildren(...syllabus.modules.map((module) => {
    const lessons = syllabus.lessons.filter((l) => l.module === module.id);
    return h("div", { class: "module" },
      h("h3", {}, h("span", { text: module.title }), h("span", { class: "small", text: module.when })),
      h("ol", { class: "lessons" }, ...lessons.map((lesson) => row(lesson, ++n))));
  }));

  // Tick boxes inside the ready lessons.
  wireTicks(document.getElementById("guide"));
}
