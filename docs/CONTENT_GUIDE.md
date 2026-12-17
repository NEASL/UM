# Content guide

How to write for the site: the voice, the sections, the lesson template, the finding template and the charts for the runner's data.

## Voice

Every lesson and every line on the site sounds like the same coach: calm, warm, curious and honest. A friend who knows a lot about running and wants you to enjoy it.

| Do | Do not |
|---|---|
| "Run easy today. You should still be able to talk." | "You MUST stay in zone 2!!!" |
| "If your knee hurts on two runs in a row, rest and see a physio." | "No pain, no gain." |
| "Missed a run? That is fine. Pick up the plan where you are." | "You failed this week." |
| "Here is a nerdy one: your heart pumps about 20 litres of blood a minute when you run hard." | Hype, slang or emojis |
| Praise the effort and the habit | Praise only fast times |

- Talk to the runner as "you". Use "we" only for the coach and runner together.
- One idea per paragraph. Short lists are good.
- At most one exclamation mark in a lesson. No emojis.
- January is a gentle month. Never push. The runner is coming back after a break.

## Writing rules

`make check` enforces the first three.

1. **At most 25 words in a sentence** on the site. Aim for 15.
2. **No long dash, no middle dash, no double hyphen.** Write two sentences, or use a comma or a colon.
3. **No words from the banned list** (`BANNED_WORDS` in `scripts/validate.py`). Use plain words.
4. Explain a running word the first time, with `<dfn>`: `<dfn>Easy pace</dfn> is a pace where you can still talk in full sentences.`
5. Use the plain word when there is one:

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
| VO2max | the most oxygen your body can use (explain it if you use it) |

6. **Numbers:** 24 hour clock (`10:30`), pace as minutes and seconds per km (`5:40 per km`), race times as `3:59:00` or `3 h 59 min`, distances with a decimal point (`21.1 km`).
7. **Time:** never a date, except race day. Write "N weeks to go" or the plan month ("in March").
8. **Health:** pain, illness or dizziness means rest and see a doctor or physio. Never "push through".

## The sections

The page has 8 fixed sections, in this order. Each one sits between `<!-- section: id -->` and `<!-- /section: id -->` in `site/index.html`. Never rename, remove or reorder them.

The sections are grouped in five views, like the pages of an app. One view shows at a time, and each section has `data-view` with the id of its view. The tabs, the views and how links work are in `docs/DESIGN_SYSTEM.md`, under "Navigation".

| # | Id | Title on the page | View (tab) | Filled by | Data |
|---|---|---|---|---|---|
| 1 | `top` | Today | Today | `sections/top.js` | `race.json`, `plan.json`, `syllabus.json` |
| 2 | `whats-new` | What's new | Today | `sections/whats-new.js` | `changelog.json` |
| 3 | `race` | The race | Race | `sections/race.js` | `race.json` |
| 4 | `plan` | The plan | Plan | `sections/plan.js` | `plan.json` |
| 5 | `analysis` | My data | My data | Data run: charts in `sections/analysis.js`, findings in HTML | `training.json` |
| 6 | `guide` | Lessons | Lessons | `sections/guide.js` and one article per ready lesson | `syllabus.json` |
| 7 | `race-week` | Race week | Race | Coach run, with lessons 79 and 82 | `plan.json` |
| 8 | `sources` | About this site | Race | HTML only | |

A section script is named after its section id, and `site/assets/js/main.js` loads it. A new data file is added to the `DATA` list in `main.js`. Any link to an id on the page works: it opens the view that holds it.

## The syllabus

`site/data/syllabus.json` lists every lesson: id, module, kind, title, a "learn" line, the week it is due (`due_weeks_to_go`) and its status (`planned` or `live`). The coach run takes planned lessons as its tasks.

`make check` keeps these rules:

- **Four lessons each week**, from the first lesson to race week. The coach runs twice a week and writes two each time.
- **Three kinds, mixed.** Never three of the same kind in a row. Each kind has at least a quarter of the lessons.
- Lessons stay in module order, and the due week never goes up.
- A lesson is `live` exactly when `index.html` has its article.

The coach may improve a planned lesson: its title, learn line, kind, module or week, to fit the runner and the data. Keep the rules above. A live lesson keeps its id and place forever.

Fit the lesson to the plan month: December is for learning and getting ready, with no runs. Running starts in January. No lesson on hard runs before February, no race pace work in January.

## The plan

`site/data/plan.json` holds the goals, one entry per month and a normal week. `make check` keeps these rules:

- **One clean, simple goal per month:** one short line, 14 words at most.
- A month with no runs (`long_run_km` 0) may only come first. December is that month: learn and get ready.
- The first month with runs goes to 12 km at most. After that the long run grows by 7 km a month at most.
- A month may have its own `week` (title and text for each item) when its week is not the normal one, like December.

The coach and data runs never change the plan without the owner's yes.

### The three kinds

| Kind | What it is | It feels like |
|---|---|---|
| Science | How the body works. One idea, explained with a number, a study or a drawing. Nerdy is welcome, but explain every word | "Oh, so that is why!" |
| Mindset | How the head helps you train, keep going and race. One tool to try: a phrase, a picture, a routine. Based on research where it can be | "I can use that on Sunday." |
| Practice | What to do: pacing, strength, food, kit, race skills. Clear steps with numbers from the plan | "Now I know what to do." |

## The lesson template

Every lesson uses this template, whatever its kind. `make check` fails if a live lesson leaves out a part or changes the order.

1. **Eyebrow:** `Lesson N · Kind`. The page adds the reading time, a link to all lessons at the top and a link to the next ready lesson at the end. A ready lesson opens on its own, as a reading page.
2. **Title:** the same as in `syllabus.json`.
3. **In short:** the main idea in one or two sentences.
4. **How it works:** the explanation. A drawing, a chart or a calculator if it helps.
5. **Did you know?** One fun, true fact, with its source in the sources line.
6. **What it means for you:** this runner, this plan month, and their own data. When the lesson is about pace, distance, heart rate, the long run, the goals or the race, use the runner's real numbers from `site/data/training.json` and the findings. Round them, never invent them, no dates. Behind the plan? Say so kindly and give the safe next step, never "catch up". No data yet? Use the plan's numbers and say the advice gets more personal once data comes in.
7. **Take it with you:** 1 to 3 short lines. In a practice lesson: small things to do this week. In a science or mindset lesson: something to notice or remember. Many lessons are just to read and enjoy, so never make this feel like homework. Plain list, no tick boxes.
8. **Sources:** one line with https links.
9. **Back link** to all lessons.

How each kind fills the same parts:

| Part | Science | Mindset | Practice |
|---|---|---|---|
| How it works | What happens in the body, with a number | Why the tool works | The steps, with numbers from the plan |
| Did you know? | A nerdy fact | A fact from research or from great runners | A tip that good runners use |
| What it means for you | This runner, now, with their data | This runner, now | This runner, now, with their data |
| Take it with you | One thing to notice or remember | One thought or tool to keep | 1 to 3 things to do this week |

Length: 250 to 900 words, so 2 to 5 minutes to read. `make check` counts.

```html
<article id="lesson-01" class="lesson" aria-labelledby="lesson-01-title">
  <p class="eyebrow">Lesson 1 · Practice</p>
  <h3 id="lesson-01-title">Start again, gently</h3>
  <p class="in-short"><strong>In short:</strong> The main idea in one or two sentences.</p>
  <h4>How it works</h4>
  <p>... <dfn>Easy pace</dfn> is a pace where you can still talk in full sentences.</p>
  <aside class="did-you-know">
    <h4>Did you know?</h4>
    <p>One fun, true fact.</p>
  </aside>
  <h4>What it means for you</h4>
  <p>...</p>
  <div class="take-away">
    <h4>Take it with you</h4>
    <ul class="plain-list">
      <li>...</li>
    </ul>
  </div>
  <p class="lesson-sources">Sources: <a href="https://example.org/">Name of the source</a>.</p>
  <p class="lesson-back"><a href="#guide">Back to all lessons</a></p>
</article>
```

- Put the article in the `guide` section, after the comment `<!-- lessons: ... -->`, in syllabus order.
- A calculator or a drawing: put its code in `sections/guide.js`, give its box an id like `lesson-16-calc`, and check its sums with a script. A calculator uses the `calc` part. A drawing uses `chart-figure` and is drawn with `drawAtWidth()` (`docs/DESIGN_SYSTEM.md`, Charts). Form fields are at least 16 px, so an iPhone does not zoom in. Never put an `h4` inside them: the four lesson parts are the only `h4` titles.
- When a lesson is live: set its status to `"live"`, add a line to `changelog.json`, and add its sources to `docs/SOURCES.md`.

## The runner's data: charts and findings

The `analysis` section ("My data") shows the runner's own training, cleanly. Until the first export, it shows the empty box.

### The numbers

A script in `scripts/analysis/` builds `site/data/training.json` from `personal/activities.csv`. It holds **weekly totals only**. Each week is named by its weeks to go. Never single runs, dates, times of day or places. `make check` allows only these fields:

```json
{
  "updated_weeks_to_go": 21,
  "weeks": [
    { "weeks_to_go": 22, "runs": 3, "km": 21.5, "time_s": 8400, "long_run_km": 8.0, "easy_pace": "6:25", "avg_hr_easy": 142, "gym": 1 }
  ]
}
```

List the weeks oldest first. Leave a field out when it is not known. A week with no runs has `"runs": 0`.

### The charts

Drawn by `sections/analysis.js`, in this order. Each follows the chart rules in `docs/DESIGN_SYSTEM.md` and is drawn with `drawAtWidth()` from `lib/dom.js`, because the My data tab is hidden when the page opens.

1. **Four tiles** (the `stats` part): runs so far, km so far, longest run, and weeks with 3 runs.
2. **Distance per week:** bars, the week you are in is the accent colour.
3. **Longest run per week:** bars, with the plan's long run for that month as a dashed line. This shows if the long run is on track.
4. **Easy pace per week:** a line. Say on the chart that lower means faster.
5. **Heart rate on easy runs:** a line, only if the data has it. A lower heart rate at the same pace means you are getting fitter.

Under each chart, the same numbers as a table inside `<details>` with the summary "Show the numbers". Draw nothing for a week with no data, and say so in the table.

### A finding

A finding is a short story the data tells. Each one answers three questions: what does the data show, what does it mean, what to do next. Findings go under the charts, newest first. Ids are `finding-NN`, counting up, and never change.

```html
<article id="finding-01" class="finding" aria-labelledby="finding-01-title">
  <p class="eyebrow">Finding 1 · January</p>
  <h3 id="finding-01-title">Your long run grew to 12 km</h3>
  <p class="in-short"><strong>In short:</strong> What the data shows, in one sentence.</p>
  <h4>What it means</h4>
  <p>...</p>
  <h4>What to do next</h4>
  <p>...</p>
</article>
```

## What's new

Add one line at the end of `site/data/changelog.json` for each change the runner should notice: a new lesson, a new chart or finding, a changed fact or plan. Not for code work.

```json
{ "n": 3, "weeks_to_go": 21, "title": "Lesson 1 is ready: start again, gently", "link": "#lesson-01" }
```

`n` counts up by one. `link` points to an id on the page.

## Race facts

Race facts live in `site/data/race.json`. Each fact has a value, the text to show, a status (`confirmed` or `not confirmed`), an https source, and the week it was checked. A fact that is not confirmed needs a note that says why. Add or update the source in `docs/SOURCES.md`.
