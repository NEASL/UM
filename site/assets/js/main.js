// Entry point. Starts the views, loads the data files, then asks each section to draw itself.
// A section's code lives in sections/<section id>.js.
import { startViews } from "./lib/views.js";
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

// If the views fail, the page stays one long page with every section.
try { startViews(); } catch (error) { console.error(error); }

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
