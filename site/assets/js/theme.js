// Light or dark theme. It follows the device setting until you pick one.
// Your pick is saved in this browser. Loaded in <head> so the page never flashes.
(function () {
  var KEY = "rtu:theme";
  var root = document.documentElement;
  var dark = window.matchMedia("(prefers-color-scheme: dark)");
  root.classList.add("js");
  try {
    var saved = localStorage.getItem(KEY);
    if (saved === "light" || saved === "dark") root.dataset.theme = saved;
  } catch (error) { /* storage is off: follow the device */ }

  function current() {
    return root.dataset.theme || (dark.matches ? "dark" : "light");
  }

  // The Safari bar takes the colour of the page, also when you picked a theme yourself.
  function paintBar() {
    var colour = getComputedStyle(document.body).backgroundColor;
    document.querySelectorAll('meta[name="theme-color"]').forEach(function (meta) {
      meta.setAttribute("content", colour);
    });
  }

  document.addEventListener("DOMContentLoaded", function () {
    if (root.dataset.theme) paintBar();
    var button = document.querySelector("[data-theme-toggle]");
    if (!button) return;
    function label() {
      button.setAttribute("aria-label", current() === "dark" ? "Switch to the light theme" : "Switch to the dark theme");
    }
    label();
    dark.addEventListener("change", label);
    button.addEventListener("click", function () {
      root.dataset.theme = current() === "dark" ? "light" : "dark";
      try { localStorage.setItem(KEY, root.dataset.theme); } catch (error) { /* not saved */ }
      label();
      paintBar();
    });
  });
})();
