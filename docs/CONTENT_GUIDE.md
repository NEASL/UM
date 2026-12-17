# Content guide

How to write for the site: the sections, a lesson, a finding from the data, and the writing rules.

## The sections

The page has 8 fixed sections, in this order. Each one sits between `<!-- section: id -->` and `<!-- /section: id -->` in `site/index.html`. Never rename, remove or reorder them.

| # | Id | Title on the page | Filled by | Data |
|---|---|---|---|---|
| 1 | `top` | Today | `sections/top.js` | `race.json`, `plan.json` |
| 2 | `whats-new` | What's new | `sections/whats-new.js` | `changelog.json` |
| 3 | `race` | The race | `sections/race.js` | `race.json` |
| 4 | `plan` | The plan | `sections/plan.js` | `plan.json` |
| 5 | `analysis` | My data | Data run: findings in HTML, charts in `sections/analysis.js` | `training.json` |
| 6 | `guide` | Lessons | `sections/guide.js` and one article per ready lesson | `syllabus.json` |
| 7 | `race-week` | Race week | Coach run, with lesson 12 | `plan.json` |
| 8 | `sources` | About this site | HTML only | |

A section script is named after its section id and is loaded in `site/assets/js/main.js`. A new data file is added to the `DATA` list in `main.js`.

## Writing rules

`make check` enforces the first three.

1. **At most 25 words in a sentence** on the site. Aim for 15.
2. **No long dash, no middle dash, no double hyphen.** Write two sentences, or use a comma or a colon.
3. **No words from the banned list** (`BANNED_WORDS` in `scripts/validate.py`). Use plain words.
4. Talk to the runner as "you". Be warm and direct. Say what to do.
5. One idea per paragraph. Short lists are good.
6. Explain a running word the first time, with `<dfn>`: `<dfn>Easy pace</dfn> is a pace where you can still talk in full sentences.`
7. Use the plain word when there is one:

| Do not write | Write |
|---|---|
| tempo run | steady run (hard, but you could keep it up for an hour) |
| intervals | short fast parts, with easy running between them |
| taper | rest before the race: you run less in the last three weeks |
| negative split | run the second half a little faster than the first |
| cadence | steps per minute |
| RPE | how hard it felt, from 1 (very easy) to 10 (all out) |
| PB | your best time |
| DOMS | sore muscles a day or two after a hard run |

8. **Numbers:** 24 hour clock (`10:30`), pace as minutes and seconds per km (`5:40 per km`), race times as `3:59:00` or `3 h 59 min`, distances with a decimal point (`21.1 km`).
9. **Time:** never a date, except race day. Write "N weeks to go" or the plan month ("in March").
10. **Health:** pain, illness or dizziness means rest and see a doctor or physio. Never "push through".

## A lesson

The coach run writes lessons. The list of lessons is `site/data/syllabus.json`. Each lesson has an id `lesson-NN`, a module, a title, a "learn" line, a task id, a due week and a status.

A ready lesson is an `<article>` in the `guide` section, after the comment `<!-- lessons: ... -->`, in syllabus order. Then set its status to `"live"`. `make check` fails if the two do not match.

A lesson has these parts, in this order:

1. **Eyebrow:** "Lesson N · module title".
2. **Title:** the same as in `syllabus.json`.
3. **In short:** the main idea in one or two sentences.
4. **Why it matters**, for this runner and this race.
5. **How to do it:** clear steps, numbers from the plan, a drawing or a calculator if it helps.
6. **Try this week:** 2 to 4 tick boxes.
7. **Sources:** one line with links.

Read in 5 minutes or less: about 300 to 600 words.

```html
<article id="lesson-01" class="lesson" aria-labelledby="lesson-01-title">
  <p class="eyebrow">Lesson 1 · Start well</p>
  <h3 id="lesson-01-title">Easy and hard running</h3>
  <p class="in-short"><strong>In short:</strong> The main idea in one or two sentences.</p>
  <h4>Why it matters</h4>
  <p>...</p>
  <h4>How to do it</h4>
  <p><dfn>Easy pace</dfn> is a pace where you can still talk in full sentences.</p>
  <div class="try">
    <h4>Try this week</h4>
    <ul class="ticks" data-ticks="lesson-01">
      <li><label class="tick"><input type="checkbox" data-id="talk-test"><span class="tick-text"><strong>Do the talk test</strong><span>On your easy run, say a full sentence out loud.</span></span></label></li>
    </ul>
  </div>
  <p class="lesson-sources">Sources: <a href="https://example.org/">Name of the source</a>.</p>
</article>
```

- The tick boxes save themselves: `wireTicks()` in `lib/ticks.js` reads `data-ticks` (where to save) and `data-id` (which box). Never change a `data-id` once it is live, or the runner loses the tick.
- A calculator or a drawing: put its code in `sections/guide.js` and give its box an id like `lesson-03-calc`. Check its sums with a script.
- When a lesson is live, add a line to `changelog.json` and tick its task in `docs/BACKLOG.md`.

## A finding from the data

The data run writes findings. Each finding answers three questions: what does the data show, what does it mean, what to do next.

Findings go in the `analysis` section, newest first, in place of the empty box. Ids are `finding-NN`, counting up, and never change.

```html
<article id="finding-01" class="finding" aria-labelledby="finding-01-title">
  <p class="eyebrow">Finding 1 · December</p>
  <h3 id="finding-01-title">Your long run grew to 12 km</h3>
  <p class="in-short"><strong>In short:</strong> What the data shows, in one sentence.</p>
  <figure class="chart-figure">
    <figcaption class="chart-title">Distance per week, in km</figcaption>
    <div class="chart" id="finding-01-chart"></div>
  </figure>
  <h4>What it means</h4>
  <p>...</p>
  <h4>What to do next</h4>
  <p>...</p>
</article>
```

The numbers come from `site/data/training.json`, which a script in `scripts/analysis/` builds from `personal/activities.csv`. It holds **weekly totals only**, each week named by its weeks to go. Never single runs, dates, times of day or places.

```json
{
  "updated_weeks_to_go": 21,
  "weeks": [
    { "weeks_to_go": 22, "runs": 3, "km": 27.5, "long_run_km": 12.0, "easy_pace": "6:25", "gym": 1 }
  ]
}
```

Charts follow `docs/DESIGN_SYSTEM.md`: drawn by `sections/analysis.js` at their real width, with the same numbers also written as text.

## What's new

Add one line at the end of `site/data/changelog.json` for each change the runner should notice: a new lesson, a new finding, a changed fact. Not for code work.

```json
{ "n": 2, "weeks_to_go": 21, "title": "Lesson 1 is ready: easy and hard running", "link": "#lesson-01" }
```

`n` counts up by one. `link` points to an id on the page.

## Race facts

Race facts live in `site/data/race.json`. Each fact has a value, the text to show, a status (`confirmed` or `not confirmed`), an https source, and the week it was checked. A fact that is not confirmed needs a note that says why. Add or update the source in `docs/SOURCES.md`.
