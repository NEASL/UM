// Views: the page shows one view at a time, like the pages of an app, with no reload.
// Each <section> in <main> has data-view: the id of its view. A view's id is the id of its first
// section, so the tab links (#top, #plan, #guide, #analysis, #race) also work as plain links.
// Without JavaScript every section shows, as one long page. Print shows every section too.
// A link to anything inside a view (#whats-new, #race-week, #finding-02) opens that view and
// scrolls to it. A ready lesson (#lesson-05) opens on its own, as a reading page.

const SITE = "Road to Utrecht";

export function startViews() {
  const root = document.documentElement;
  const main = document.querySelector("main");
  const sections = [...main.querySelectorAll(":scope > section[data-view]")];
  const tabs = [...document.querySelectorAll(".tabs a[href^='#']")];
  if (!sections.length || !tabs.length) return;

  const views = new Map();
  for (const section of sections) {
    if (!views.has(section.dataset.view)) views.set(section.dataset.view, []);
    views.get(section.dataset.view).push(section);
  }
  const home = sections[0].dataset.view;
  const startTitle = document.title;

  // What an address points to: the view, the element and the lesson to read, if any.
  function resolve(hash) {
    let id = (hash || "").replace(/^#/, "");
    // A link that was cut short cannot be decoded. Then it is read as it is, and opens the first view.
    try { id = decodeURIComponent(id); } catch (error) { /* keep it as it is */ }
    if (!id) return { view: home, el: null, lesson: null };
    const el = document.getElementById(id);
    const section = el ? el.closest("main > section[data-view]") : null;
    if (section) return { view: section.dataset.view, el, lesson: el.closest("article.lesson") };
    // A lesson that is not ready yet: show the list of lessons.
    const guide = document.getElementById("guide");
    if (/^lesson-\d+$/.test(id) && guide) return { view: guide.dataset.view, el: guide, lesson: null };
    return null;
  }

  function headingOf(el) {
    if (el.matches("h1, h2, h3, h4")) return el;
    return el.querySelector("h1, h2, h3, h4") || el;
  }

  function show({ view, el, lesson }, { focus = false, y = null } = {}) {
    for (const [id, list] of views) {
      for (const section of list) section.classList.toggle("is-active", id === view);
    }
    for (const a of tabs) {
      if (a.getAttribute("href") === `#${view}`) a.setAttribute("aria-current", "page");
      else a.removeAttribute("aria-current");
    }
    // A lesson opens on its own: its section shows only that lesson.
    const reading = lesson ? lesson.closest("main > section") : null;
    for (const section of sections) section.classList.toggle("is-reading", section === reading);
    for (const article of main.querySelectorAll("article.lesson")) {
      article.classList.toggle("is-open", article === lesson);
    }

    const first = views.get(view)[0];
    const target = lesson || el || first;
    const heading = headingOf(target === first ? first : target);
    const tab = tabs.find((a) => a.getAttribute("href") === `#${view}`);
    if (lesson) document.title = `${heading.textContent.trim()} · ${SITE}`;
    else document.title = view === home ? startTitle : `${tab ? tab.textContent.trim() : heading.textContent.trim()} · ${SITE}`;

    // A new view starts at its top. Back and forward return to where you were.
    if (y !== null) window.scrollTo(0, y);
    else if (target === first || lesson) window.scrollTo(0, 0);
    else target.scrollIntoView({ block: "start" });

    if (focus) {
      if (!heading.hasAttribute("tabindex")) heading.setAttribute("tabindex", "-1");
      heading.focus({ preventScroll: true });
    }
  }

  document.addEventListener("click", (event) => {
    if (event.defaultPrevented || event.button !== 0) return;
    if (event.metaKey || event.ctrlKey || event.shiftKey || event.altKey) return;
    const link = event.target.closest("a[href^='#']");
    if (!link) return;
    const hash = link.getAttribute("href");
    const target = resolve(hash);
    if (!target) return;
    event.preventDefault();
    if (hash !== location.hash) {
      history.replaceState({ ...history.state, y: window.scrollY }, "");
      history.pushState({}, "", hash);
    }
    show(target, { focus: true });
  });

  // The back and forward buttons, and an address typed by hand.
  window.addEventListener("hashchange", () => {
    const target = resolve(location.hash);
    if (!target) return;
    const y = history.state && typeof history.state.y === "number" ? history.state.y : null;
    show(target, { focus: true, y });
  });

  if ("scrollRestoration" in history) history.scrollRestoration = "manual";
  root.classList.add("has-views");
  show(resolve(location.hash) || resolve(""));
}
