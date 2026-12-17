// Section #guide: the list of lessons (the syllabus) from data/syllabus.json.
// A ready lesson is an <article class="lesson" id="lesson-NN"> in index.html. The list links to it.
import { h } from "../lib/dom.js";
import { daysToRace, plural, weeksToGo } from "../lib/time.js";

const WORDS_PER_MINUTE = 200;

// Add "N min read" to the eyebrow of each ready lesson.
function addReadingTime() {
  for (const article of document.querySelectorAll("article.lesson")) {
    const words = article.textContent.trim().split(/\s+/).length;
    const eyebrow = article.querySelector(".eyebrow");
    if (eyebrow) eyebrow.append(h("span", { class: "read-time", text: ` · ${Math.max(1, Math.round(words / WORDS_PER_MINUTE))} min read` }));
  }
}

export function renderGuide({ syllabus, race }) {
  const nowWeeks = weeksToGo(daysToRace(race.facts.find((f) => f.id === "date").value));
  const kinds = Object.fromEntries(syllabus.kinds.map((k) => [k.id, k.title]));
  const lessons = syllabus.lessons.map((lesson, i) => ({ ...lesson, n: i + 1 }));
  const live = lessons.filter((l) => l.status === "live");

  const percent = Math.round((live.length / lessons.length) * 100);
  document.getElementById("guide-progress").replaceChildren(
    h("span", { text: `${live.length} of ${lessons.length} lessons ready` }),
    h("span", { class: "progress-bar", role: "img", "aria-label": `${percent} percent ready` }, h("span", { style: `width: ${percent}%` })));

  // The module you are in now: the one with the first lesson that is due this week or later.
  const next = lessons.find((l) => l.due_weeks_to_go <= nowWeeks) || lessons.at(-1);

  const row = (lesson) => {
    const ready = lesson.status === "live";
    let text = `At ${plural(lesson.due_weeks_to_go, "week")} to go`;
    if (lesson.due_weeks_to_go === nowWeeks) text = "This week";
    if (lesson.due_weeks_to_go > nowWeeks) text = "Coming soon";
    const when = ready ? h("span", { class: "badge", text: "Ready" }) : h("span", { class: "badge quiet", text });
    return h("li", { class: ready ? "lesson-row" : "lesson-row planned" },
      h("span", { class: "lesson-n", text: String(lesson.n) }),
      h("span", {},
        h("span", { class: "lesson-kind", text: kinds[lesson.kind] }),
        ready
          ? h("a", { class: "lesson-title", href: `#${lesson.id}`, text: lesson.title })
          : h("span", { class: "lesson-title", text: lesson.title }),
        h("span", { class: "lesson-learn", text: lesson.learn })),
      when);
  };

  document.getElementById("guide-syllabus").replaceChildren(...syllabus.modules.map((module) => {
    const own = lessons.filter((l) => l.module === module.id);
    const ready = own.filter((l) => l.status === "live").length;
    return h("details", { class: "module", open: module.id === next.module },
      h("summary", {},
        h("span", { class: "module-title", text: module.title }),
        h("span", { class: "module-meta", text: `${module.when} · ${ready} of ${own.length} ready` })),
      h("ol", { class: "lessons" }, ...own.map(row)));
  }));

  addReadingTime();
}
