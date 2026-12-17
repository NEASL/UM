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
