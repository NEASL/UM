# Design system · "Calm and clear"

This design is locked. A new colour, font, size, space or layout needs the owner's yes. `make check` compares this file with `site/assets/css/style.css`: the colour tokens, the font, the type scale, the weights and the spacing.

The feel: calm, modern and quiet. One thing at a time, lots of space, one font, few lines and almost no boxes. It is made for an iPhone in one hand first, then an iPad, then a desktop.

## Principles

1. **One view at a time.** The page has five views, like the pages of an app. A tab bar at the bottom of the iPhone, tabs in the header on a bigger screen.
2. **Size, colour and space show what matters.** Not bold. Body text is regular. Titles are semibold. Nothing else is.
3. **Space first, then a thin line, then a box.** Most things need only space. A thin line splits the items of a list. A box is rare, and never sits in another box.
4. **One accent colour, used little:** links, the tab you are on, "now", and the main goal.
5. **Quiet details.** Small labels in sentence case. Badges only where they mean something. Numbers that line up.
6. **Fast and soft.** A view opens at once, at its top. Movement is short and gentle, and none when the device asks for less motion.

## Colours

Every colour is a token in the block between `/* tokens:start */` and `/* tokens:end */` in `style.css`. Each token has a light and a dark value, written as `light-dark(light, dark)`. No colour may appear anywhere else in the CSS. The favicon uses token colours only.

The light theme is warm paper with near black ink. The dark theme is a warm charcoal with soft white text. The accent is a calm spruce green: deep in light, soft in dark.

| Token | Light | Dark | Use |
|---|---|---|---|
| `--bg` | `#F6F4EF` | `#151412` | Page background, header and tab bar |
| `--surface` | `#FFFFFF` | `#1D1C19` | The few boxes: "Take it with you" |
| `--surface-2` | `#EDEAE3` | `#262420` | Quiet fills: chart bars, the progress track, the theme button |
| `--text` | `#1C1B18` | `#ECE9E3` | Main text and titles |
| `--muted` | `#67625A` | `#A39E95` | Second level text: labels, notes, the tabs you are not on |
| `--rule` | `#E3DFD6` | `#2C2A26` | Thin lines between items |
| `--control` | `#8C867C` | `#7A756C` | Outlines that must be seen: month dots, dashed chart marks |
| `--accent` | `#22675A` | `#7DC2AE` | Links, the tab you are on, "now", goal A |
| `--accent-soft` | `#E0ECE7` | `#1B2A25` | Fill behind accent: the active tab, "Did you know?", badges |
| `--on-accent` | `#FFFFFF` | `#0E1714` | Text and marks on an accent fill |
| `--warn` | `#8A4A10` | `#E8B07A` | Warnings and "not confirmed" |
| `--warn-soft` | `#F7E9D8` | `#2D2319` | Fill behind a warning |
| `--shadow` | `#1C1B1814` | `#00000066` | Not used now. Kept for a raised part, if one is ever needed |

Contrast: `make check` tests every text pair for at least 4.5 to 1, and controls for at least 3 to 1, in both themes.

Never use colour alone to carry meaning. The tab you are on also has a soft pill or a line. "Now" is also written. "Not confirmed" is a word, not only a colour.

## Font

Font name: Inter

- One file: `site/assets/fonts/inter-latin-opsz-wght-normal.woff2`. Inter 4, Latin letters, weights 100 to 900 and optical sizes 14 to 32. Licence: `OFL.txt` next to it.
- Why Inter: it is clean and modern, very easy to read on a screen, and its numbers line up. It has an optical size: big numbers and titles get the finer "display" shapes by themselves.
- Where it came from: the Latin file that Google Fonts serves for Inter with both axes (`opsz` and `wght`), the official build from the Inter project. The licence is the `OFL.txt` from the Google Fonts repo for Inter. To update it, download the same Latin file again and keep the file name.
- Use `font-family: var(--font)`. Never the `font:` shorthand.
- Numbers that change or line up use `font-variant-numeric: tabular-nums` (class `num`).

## Type scale

Six sizes, no more. Each size has a token and one job. `make check` fails on a `font-size` that does not use one of these tokens.

| Token | Size | Line height | Job |
|---|---|---|---|
| `--size-display` | `clamp(80px, 24vw, 120px)` | 0.9 | The countdown number. Nothing else |
| `--size-title` | 28 px | 1.15 | The title of a section, a lesson or a finding |
| `--size-heading` | 20 px | 1.3 | A title inside a section, a lesson part, a stat value, "In short", goal times |
| `--size-body` | 17 px | 1.55 | Body text, rows, links. On every screen |
| `--size-small` | 15 px | 1.45 | Second lines, notes, meta, the footer, header tabs |
| `--size-label` | 13 px | 1.35 | Labels: tab bar, eyebrows, badges, chart text |

Three weights, no more. `make check` fails on a fourth.

| Weight | Use |
|---|---|
| 300 | The countdown number only |
| 400 | Everything that is not a title. Body text is always regular |
| 600 | Titles (h1 to h4), `strong`, `dfn` and the brand name. Use `strong` rarely |

- Sentence case for every title and label. No labels in capitals.
- Text lines are at most `--measure` (32 em), about 65 characters.
- Titles get a little less letter spacing. Body text gets none.
- Long titles use `text-wrap: balance`, paragraphs use `text-wrap: pretty`.

## Space

One scale, in steps of 4 px. Use the tokens for margin, padding and gaps. `make check` fails on a pixel value for margin, padding or gap that is not a step of 4.

| Token | Value | Token | Value |
|---|---|---|---|
| `--space-1` | 4 px | `--space-5` | 24 px |
| `--space-2` | 8 px | `--space-6` | 32 px |
| `--space-3` | 12 px | `--space-7` | 48 px |
| `--space-4` | 16 px | `--space-8` | 64 px |

- Side space (`--gutter`): 24 px on a phone, 16 px under 360 px wide, 32 px from 720 px, never less than the safe area.
- Between the sections of one view: `--space-8`. Between a title and its text: `--space-2` to `--space-4`.
- Inside a list: `--space-3` or `--space-4` above and below each item, with a thin line between items.

## Shape

- Corners: `--radius` 16 px for the few boxes, `--radius-s` 8 px for small things: badges, focus rings, the header tabs. Dots, the progress bar and the tab pill are fully round.
- Lines: 1 px in `--rule`. A line splits items. It never frames the whole page.
- No shadows. Depth comes from the background colours.
- Anything you tap is at least `--tap` 44 px high and wide.

## Layout

| Screen | Width | Layout |
|---|---|---|
| Phone | under 720 px | One column. The header scrolls away with the page. The tab bar is fixed at the bottom, in thumb reach |
| iPad and desktop | 720 px and up | The header sticks at the top, with the tabs in a row. One column in the middle, `--page` 680 px at most |

- The header, the page and the footer line up on the same column.
- The page never scrolls sideways, from 320 px wide and up.
- With `viewport-fit=cover`, the header, the page and the tab bar keep clear of the notch and the home bar with `env(safe-area-inset-*)`.
- The page always has room under it for the tab bar, so the tab bar never covers content.

## Navigation: five views

The page is split into five views. One view shows at a time. The sections stay in `index.html` in their fixed order; each `<section>` has `data-view` with the id of its view. `site/assets/js/lib/views.js` shows one view and hides the others.

| Tab | Address | Sections | Icon |
|---|---|---|---|
| Today | `#top` | `top`, `whats-new` | Calendar |
| Plan | `#plan` | `plan` | Road |
| Lessons | `#guide` | `guide` | Open book |
| My data | `#analysis` | `analysis` | Bar chart |
| Race | `#race` | `race`, `race-week`, `sources` | Flag |

- **One menu.** A single `<nav class="tabs">` in the header, with one real link per view. On a phone CSS turns it into the tab bar at the bottom: a line icon over a short label, a soft accent pill behind the icon of the tab you are on. From 720 px it is a row of text tabs in the header, with a short accent line under the tab you are on.
- **Addresses.** A view's address is the id of its first section, so `#plan` works with and without JavaScript. The back button and shared links work.
- **Deep links.** A link to anything inside a view opens that view and scrolls to it: `#whats-new`, `#race-week`, `#sources`, `#finding-NN`. A ready lesson, `#lesson-NN`, opens in the Lessons view as a reading page on its own, with a link back to all lessons at the top and at the end. A link to a lesson that is not ready opens the list of lessons.
- **A switch** is instant, needs no reload and starts at the top of the new view. The back button brings you back to where you were. Tapping the tab you are on takes you to its top.
- **Access.** The tab you are on has `aria-current="page"`. After a switch, focus moves to the heading of the new view, or of the part you asked for. The page title changes with the view.
- **No JavaScript:** every section shows, as one long page, and the tabs jump to the sections.
- **Print:** every section prints, one after another. The tabs and the theme button are hidden.

## Parts

Use these classes. A new part needs the owner's yes.

| Part | Class | What it is |
|---|---|---|
| Header | `site-head`, `brand`, `brand-mark`, `brand-name` | A slim header: a small mark and the name, the tabs, the theme button |
| Tabs | `tabs`, `tab-icon` | The one menu: the tab bar on a phone, a row of tabs from 720 px |
| Theme button | `theme-toggle` | A quiet round button: 32 px to see, 44 px to tap. A moon in light, a sun in dark |
| Eyebrow | `eyebrow` | A small muted label above a title, in sentence case |
| Lead | `lead` | One or two muted lines under a title |
| Countdown | `count`, `count-number`, `count-unit` | The big light number and its unit |
| Stats | `stats`, `stat` | Label and value pairs. Rows split by thin lines on a phone, columns from 720 px. No boxes |
| Rows | `rows`, `row`, `row-text`, `row-title`, `row-note`, `row-link` | A list split by thin lines. A title, a muted line under it, and a chevron when the row is a link |
| Badge | `badge`, `badge warn` | A small label on a soft fill. Only for "now", "this week" and "not confirmed" |
| Facts | `facts`, `fact`, `fact-note` | Race facts: a label, the value and a note |
| Goals | `goals`, `goal`, `goal main` | The three goals. Rows on a phone, three columns from 720 px. Goal A is `main` |
| Chart | `chart-figure`, `chart-title`, `chart`, `numbers` | An SVG chart on the page, with no box, and its numbers in a table |
| Months | `months`, `month`, `month now` | The plan as a quiet timeline: a dot per month on a thin line. The month you are in has a filled dot and "Now" |
| Callout | `callout` | A health or safety note on a warm fill |
| Empty state | `empty`, `empty-icon` | "Not here yet": an icon in a soft circle, a title and a line, centred |
| Progress | `progress`, `progress-bar` | Lessons ready, with a thin bar |
| Lesson list | `module`, `lessons`, `lesson-row`, `lesson-n`, `lesson-title`, `lesson-learn`, `lesson-meta` | The syllabus. One module is open: the one you are in now. A ready lesson is a link with a chevron |
| Lesson | `lesson`, `in-short`, `did-you-know`, `take-away`, `lesson-sources`, `lesson-back`, `lesson-up`, `lesson-next` | A ready lesson, as a reading page. The page adds `lesson-up` (all lessons, at the top) and `lesson-next` (the next ready lesson). Template: `docs/CONTENT_GUIDE.md` |
| Finding | `finding`, `in-short` | One finding from the data. Template: `docs/CONTENT_GUIDE.md` |
| Calculator | `calc`, `calc-field`, `calc-result` | A calculator in a lesson: labelled fields, 44 px high, and the result in larger text. One quiet box. A drawing in a lesson uses `chart-figure` and `chart`, like a chart |
| Plain list | `plain-list` | A normal list with soft bullets |
| About | `about` | Three short blocks side by side from 720 px |
| Footer | `site-foot` | One quiet line |

How the lesson parts look:

- **In short:** larger text (`--size-heading`), with a thin accent line on its left. "In short:" is in the accent colour.
- **Did you know?** A soft accent fill with round corners. The title is small and in the accent colour.
- **Take it with you:** a white box (`--surface`) with a thin line and round corners. Soft accent bullets.
- **Sources** and the **back link:** small text under a thin line.

## Charts

1. SVG only, drawn by our own JavaScript with `s()` from `lib/dom.js`. No chart library.
2. Draw with `drawAtWidth(box, draw)` from `lib/dom.js`. It draws at the real width of the box, again when the width changes, and at the width of the column while the view is hidden. Never scale the text with the drawing. `make check` stops a section script that draws an SVG without it.
3. No box around a chart. A short title above it (`chart-title`), in small muted text.
4. Bars: `--surface-2` with round tops and no outline. The bar for "now" is `--accent`. A target or the race is a dashed outline in `--control`.
5. Lines: 2 px in `--accent`, round joins, a small dot per week. A target is a dashed line in `--control`.
6. No grid. One base line in `--rule`. The value sits above each bar in `--size-label`, `--text`; labels under the base line in `--size-label`, `--muted`.
7. At most two colours in one chart: the quiet fill and the accent.
8. The SVG has `role="img"` and an `aria-label` that says all the numbers. The same numbers are also on the page as text: a table inside `<details class="numbers">` with the summary "Show the numbers".

## Icons

Line icons on a 24 px grid, 1.75 px strokes, round ends, in `currentColor`. They are drawn in the HTML or by our own code, never loaded from another website. Every icon has `aria-hidden="true"`; the text next to it says what it means.

## iPhone and touch

- `make check` opens the page in a real browser at 390 px (iPhone), 320 px (iPhone SE, the smallest), 820 px (iPad) and 1280 px, in light and dark. It taps every tab and follows every link. It fails on sideways scroll, a control under 44 px, a chart drawn at the wrong size or an error in the console. The page never scrolls sideways.
- `make look PAGE=<address>` saves screenshots of one address at iPhone and desktop size, so you can read it as the runner does.
- Use it with one hand: the tabs are in thumb reach, and every tap target is at least 44 px.
- Form fields are at least 16 px, so Safari does not zoom in when you tap them.
- Hover colours are for a mouse only: every `:hover` rule sits inside `@media (hover: hover)`. On a touch screen a tap would leave the colour on. `make check` stops a `:hover` rule outside it.
- The `theme-color` tags in `index.html` use the `--bg` token, so the Safari bar matches the page. Colours in `index.html` must be tokens too.
- `format-detection` is off, so Safari does not turn numbers into phone links.
- The colours use `light-dark()`, which needs Safari 17.5 or newer.

## Motion and themes

- Movement is short: 150 to 200 ms. A new view fades in, and colours change softly. No smooth scrolling.
- When the device asks for reduced motion, there is no movement at all.
- Focus rings are 2 px in `--accent`, a little away from the thing in focus. They show for the keyboard only.
- The theme follows the device. The theme button switches it and saves the choice in this browser.
