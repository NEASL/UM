# Issues

Technical problems, how they were fixed, and what to remember. Newest at the bottom.

Each entry: **Problem**, **Fix**, **Remember**.

## Countdown was one hour off in Python

- **Problem:** In Python, subtracting two times that share the same `zoneinfo` time zone ignores the change between winter and summer time. The countdown to race day was one hour off.
- **Fix:** Turn both times into UTC first, then subtract. `site/assets/js/lib/time.js` does the same in the browser.
- **Remember:** Always compare times in UTC. Race day is in summer time (UTC+2), today may be in winter time (UTC+1).

## Chart text was tiny on phones

- **Problem:** An SVG chart with a fixed `viewBox` shrinks its text on a narrow screen until it cannot be read.
- **Fix:** `site/assets/js/sections/plan.js` draws the chart at the real width of its box, and draws it again when the width changes.
- **Remember:** Draw each chart at its real size. Never scale text with the drawing.

## A CSS shorthand broke the font

- **Problem:** A `font:` shorthand with `inherit` in it is not valid CSS, so the browser dropped the whole line.
- **Fix:** Use `font-family: var(--font)` and set size and weight on their own lines.
- **Remember:** Do not use the `font:` shorthand.

## Wide goal tiles made the page scroll sideways on a phone

- **Problem:** Three goal tiles in a grid with `1fr` columns grew wider than a 360 px screen because of their long numbers.
- **Fix:** Columns are `minmax(0, 1fr)` and the goal time uses `clamp()` for its size.
- **Remember:** Test every new part at 360 px wide. Grid columns with text inside need `minmax(0, 1fr)`.

## The first deploy failed: Pages was not turned on

- **Problem:** The check job passed, but the deploy job stopped with "Get Pages site failed". GitHub Pages was not yet set to build from GitHub Actions.
- **Fix:** The owner sets repo settings, Pages, Source to "GitHub Actions". Then run the workflow again from the Actions tab, or push again.
- **Remember:** The deploy needs that setting. An agent cannot change it. Also keep the actions on their newest main version: an old one gave a warning about Node.js 20.

## A chart in a hidden view was drawn at the wrong size

- **Problem:** The plan chart is drawn when the data loads, often while the Plan view is hidden. A hidden box has no width, so the chart was drawn 260 px wide. On screen it was drawn again when the view opened, but in print it was stretched and its text grew almost three times.
- **Fix:** `drawAtWidth()` in `site/assets/js/lib/dom.js` uses the width of the column while the box is hidden, and draws again when the box gets its real width. The SVG may shrink to fit (`max-width: 100%`), but it never grows.
- **Remember:** A view that is not shown has no size. Draw every chart and drawing with `drawAtWidth()`. `make check` stops a section script that draws an SVG without it.

## The browser's own jump to an address hid the header

- **Problem:** Opening the page at an address such as `#top` or `#plan`, the browser jumped to that section after the views had started. On a phone this scrolled the header, with the theme button, out of sight.
- **Fix:** The first section of the open view, and an open lesson, get `scroll-margin-top: 100vh`. The browser's jump then lands at the very top. Links to parts lower in a view, like `#whats-new`, still land on that part.
- **Remember:** The browser may jump to the address after your code has run. Test every address by loading the page with it, not only by clicking.
