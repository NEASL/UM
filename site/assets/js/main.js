// Entry point. Loads the data files, then asks each section to draw itself.
// A section's code lives in sections/<section id>.js.
import { renderTop } from "./sections/top.js";
import { renderWhatsNew } from "./sections/whats-new.js";
import { renderRace } from "./sections/race.js";
import { renderPlan } from "./sections/plan.js";
import { renderGuide } from "./sections/guide.js";

const DATA = ["race", "plan", "changelog", "syllabus"];

async function loadData() {
  const pairs = await Promise.all(DATA.map(async (name) => {
    const response = await fetch(`data/${name}.json`);
    if (!response.ok) throw new Error(`Could not load data/${name}.json (${response.status})`);
    return [name, await response.json()];
  }));
  return Object.fromEntries(pairs);
}

// Highlight the section you are reading in the section list.
function followSections() {
  const links = new Map([...document.querySelectorAll(".toc a")].map((a) => [a.hash.slice(1), a]));
  const observer = new IntersectionObserver((entries) => {
    for (const entry of entries) {
      if (!entry.isIntersecting) continue;
      for (const a of links.values()) a.removeAttribute("aria-current");
      const link = links.get(entry.target.id);
      if (link) {
        link.setAttribute("aria-current", "true");
        link.scrollIntoView({ block: "nearest", inline: "nearest" });
      }
    }
  }, { rootMargin: "-20% 0px -70% 0px" });
  document.querySelectorAll("main > section").forEach((section) => observer.observe(section));
}

followSections();
loadData()
  .then((data) => {
    // Each section draws itself. If one fails, the others still show.
    for (const render of [renderTop, renderWhatsNew, renderRace, renderPlan, renderGuide]) {
      try { render(data); } catch (error) { console.error(error); }
    }
  })
  .catch((error) => {
    console.error(error);
    document.getElementById("top-phase").textContent = "The page could not load its data. Please reload.";
  });
