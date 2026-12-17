// A list of tick boxes whose state is saved in this browser.
import { h } from "./dom.js";
import { load, save } from "./store.js";

// items: [{ id, title, text }]. storeKey: where the ticks are saved.
export function tickList(list, items, storeKey) {
  const ticked = new Set(load(storeKey, []));
  list.replaceChildren(...items.map((item) => {
    const box = h("input", { type: "checkbox", id: `${storeKey}-${item.id}` });
    box.checked = ticked.has(item.id);
    box.addEventListener("change", () => {
      if (box.checked) ticked.add(item.id); else ticked.delete(item.id);
      save(storeKey, [...ticked]);
    });
    return h("li", {},
      h("label", { class: "tick", for: box.id },
        box,
        h("span", { class: "tick-text" }, h("strong", { text: item.title }), item.text ? h("span", { text: item.text }) : null)));
  }));
}

// Tick boxes written in index.html, for example in a lesson:
// <ul class="ticks" data-ticks="lesson-01"> with <input type="checkbox" data-id="easy-run"> inside.
// This restores their saved state and saves each change.
export function wireTicks(root) {
  for (const list of root.querySelectorAll("[data-ticks]")) {
    const key = list.dataset.ticks;
    const ticked = new Set(load(key, []));
    for (const box of list.querySelectorAll("input[type=checkbox][data-id]")) {
      box.checked = ticked.has(box.dataset.id);
      box.addEventListener("change", () => {
        if (box.checked) ticked.add(box.dataset.id); else ticked.delete(box.dataset.id);
        save(key, [...ticked]);
      });
    }
  }
}
