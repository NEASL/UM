# Design system · "Calm Coach"

This design is locked. A new colour, font, size or layout needs the owner's yes. `make check` compares this file with `site/assets/css/style.css`.

The feel: calm, clear, friendly. Big numbers, plenty of space, one readable font, soft cards. It is made for an iPhone in one hand first, then a tablet, then a desktop.

## Colours

Every colour is a token in the block between `/* tokens:start */` and `/* tokens:end */` in `style.css`. Each token has a light and a dark value. No colour may appear anywhere else in the CSS. The favicon uses token colours only.

| Token | Light | Dark | Use |
|---|---|---|---|
| `--bg` | `#F7F7F4` | `#101315` | Page background |
| `--surface` | `#FFFFFF` | `#181C1F` | Cards and tiles |
| `--surface-2` | `#F0EFEA` | `#1F2427` | Quiet fills: stats, planned bars, quiet badges |
| `--text` | `#1A1F22` | `#E8EAE8` | Main text |
| `--muted` | `#566065` | `#9DA6A9` | Second level text: labels, notes |
| `--rule` | `#E2E0DA` | `#2A3034` | Lines and card borders |
| `--control` | `#7B8589` | `#76818A` | Borders of buttons, chart bars, dashed boxes |
| `--accent` | `#2B6A6E` | `#7FC0BA` | Links, "now", the main goal, lesson kinds |
| `--accent-soft` | `#E2EEEC` | `#1D2D2D` | Fill behind accent text |
| `--on-accent` | `#FFFFFF` | `#0E1A1A` | Text and marks on an accent fill |
| `--warn` | `#8A4A06` | `#F0B46B` | Warnings and "late" |
| `--warn-soft` | `#FBEEDD` | `#2E2416` | Fill behind a warning |
| `--shadow` | `#1A1F2212` | `#00000059` | Card shadow |

Contrast: `make check` tests every text pair for at least 4.5 to 1, and controls for at least 3 to 1, in both themes.

Never use colour alone to carry meaning. "Now" also has a word or a mark; "late" is also written.

## Font

Font name: Atkinson Hyperlegible Next

- One file: `site/assets/fonts/atkinson-hyperlegible-next-latin-wght-normal.woff2`, weights 200 to 800, Latin letters. Licence: `OFL.txt` next to it.
- Use `font-family: var(--font)`. Never the `font:` shorthand.
- Numbers that change or line up use `font-variant-numeric: tabular-nums` (class `num`).

| Text | Size | Weight |
|---|---|---|
| Body | 17 px on a phone, 18 px from 720 px | 400, line height 1.6 |
| Section title (h2) | 30 px, 34 px from 720 px | 700 |
| Title inside a section (h3) | 20 px, 24 px in a lesson or finding | 700 |
| Small title (h4) | 18 px | 700 |
| Lead line under a section title | 18 px, muted | 400 |
| Small text, notes | 14 to 15 px | 400 |
| Labels, badges, eyebrows | 13 px | 700 |
| Countdown number | `clamp(88px, 26vw, 140px)` | 700 |

## Space and shape

| Token | Value | Token | Value |
|---|---|---|---|
| `--space-1` | 4 px | `--space-5` | 24 px |
| `--space-2` | 8 px | `--space-6` | 32 px |
| `--space-3` | 12 px | `--space-7` | 48 px |
| `--space-4` | 16 px | `--space-8` | 72 px |

- Corners: `--radius` 18 px for cards, `--radius-s` 10 px for tiles and rows. Badges are fully round.
- Text column: `--measure` 760 px at most.
- Anything you tap is at least `--tap` 44 px high.

## Layout

| Screen | Width | Layout |
|---|---|---|
| Phone | under 720 px | One column. The section list sits at the top, sticks while you scroll, and scrolls sideways |
| Tablet | 720 px and up | More side space. Facts and months in 2 columns, stats in 3 tiles, lesson rows with the badge on the right |
| Desktop | 1100 px and up | The section list moves to a column on the left (200 px) and sticks. Text column 760 px |

The page must never scroll sideways, from 360 px wide and up.

## Parts

Use these classes. A new part needs the owner's yes.

| Part | Class | What it is |
|---|---|---|
| Card | `card`, `card-head`, `card-title` | White box with a soft shadow |
| Badge | `badge`, `badge warn`, `badge quiet` | Small round label |
| Stats | `stats`, `stat` | Rows on a phone, tiles from 720 px |
| Rows | `rows`, `row`, `row-text` | A list of items, each with a bold title and a muted line, split by thin lines |
| Card sub title | `card-sub` | A small title inside a card, with a line above |
| Facts | `facts`, `fact`, `fact-note` | Race facts with a badge each |
| Goals | `goals`, `goal`, `goal main` | Three goal tiles; goal A is `main` |
| Chart | `chart-figure`, `chart-title`, `chart` | An SVG chart in a box |
| Months | `months`, `month`, `month now` | The plan, one row per month |
| Callout | `callout` | A health or safety note on a warm fill |
| Empty state | `empty`, `empty-icon` | A dashed box for "not here yet" |
| Progress | `progress`, `progress-bar` | Lessons ready |
| Lesson list | `module` (a `details` box), `lessons`, `lesson-row`, `lesson-kind` | The syllabus. One module is open: the one you are in now |
| Lesson | `lesson`, `in-short`, `did-you-know`, `take-away`, `lesson-sources`, `lesson-back` | A ready lesson. Template: `docs/CONTENT_GUIDE.md` |
| Finding | `finding`, `in-short` | One finding from the data. Template: `docs/CONTENT_GUIDE.md` |
| Plain list | `plain-list` | A normal list with bullets |

## Charts

1. SVG only, drawn by our own JavaScript with `s()` from `lib/dom.js`. No chart library.
2. Draw at the real width of the box, and again when the width changes. Never scale the text with the drawing.
3. Bars: fill `--surface-2` with a `--control` line. The bar for "now" is `--accent`. A target or the race is a dashed line in `--text`.
4. Labels 13 px `--muted`. Values 15 px bold `--text`, above the bar.
5. At most two colours in one chart.
6. The SVG has `role="img"` and an `aria-label` that says all the numbers. The same numbers are also on the page as text, in a list or a table next to the chart.

## iPhone and touch

- Test at 390 px wide (an iPhone) and at 320 px (the smallest). The page never scrolls sideways.
- Everything you tap is at least 44 px high, with space around it.
- Form fields are at least 16 px, so Safari does not zoom in when you tap them.
- The `theme-color` tags in `index.html` use the `--bg` token, so the Safari bar matches the page. Colours in `index.html` must be tokens too.
- `format-detection` is off, so Safari does not turn numbers into phone links.
- The colours use `light-dark()`, which needs Safari 17.5 or newer.

## Motion and themes

- No animation. Smooth scrolling only, and it turns off when the device asks for reduced motion.
- The theme follows the device. The button in the header switches it and saves the choice in this browser.
- Print: the section list and the theme button are hidden.
