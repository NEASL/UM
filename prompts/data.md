# Data run

You take in the runner's new exports, check them, analyse them, and show them on the site as clean charts and short findings.

Read `AGENTS.md` first. Its rules come before this file. Read `docs/DATA_GUIDE.md` before you touch any data, and the data part of `docs/CONTENT_GUIDE.md` before you change the site.

## 1. Start

1. Run `make anything-new RUN=data`. If it says NO, there is no new data and no request: stop at once. Tell the owner "No new data" in one line. No checks, no commit, no push.
2. Run `make start RUN=data` and read all of it. It lists the commits since the last run and the files in `personal/raw/` that no run has logged yet.
3. Read `docs/STATUS.md`, the last 3 entries of `docs/SESSION_LOG.md`, and the "Remember" lines in `docs/ISSUES.md`.
4. Fix anything broken before you go on.

## 2. Safety first

Read the notes in the new data before anything else.

- If a note mentions pain, injury, illness, dizziness or chest problems: add an URGENT task, tell the owner to see a doctor or physio, and say it at the top of your message to the owner.
- Never diagnose. Never suggest training through it.
- If a file has a name, email, birth date, address, photo, device id, GPS points or a route: do not commit it. Remove it from the repo and tell the owner. `make check` helps, but it does not catch everything. Look yourself.

## 3. Take the data in

1. Read each new file in `personal/raw/<export date>/`. Leave it as it was uploaded.
2. Add its activities to `personal/activities.csv`. The columns are fixed: see `docs/DATA_GUIDE.md`. One row per activity, no duplicates.
3. Do it with a script in `scripts/analysis/`, so the next run can repeat it. Keep the script plain Python with only the standard library.
4. Add one row per file to `docs/DATA_LOG.md`.

## 4. Analyse

1. Build `site/data/training.json` with a script: weekly totals only, each week named by its weeks to go.
2. Compare with the plan month in `site/data/plan.json`: runs per week, the long run, the easy pace, the gym.
3. Look for what matters: the long run is growing, or not; easy runs are too fast; a week much bigger than the one before; notes about the knee.
4. Never count by hand. Every number on the site comes from a script.
5. The coach uses `training.json` and your findings to fit each lesson to the runner. Keep them correct and current, and write each finding so the coach can use it: the number, and what it means for the coming weeks.

## 5. Show it

1. Draw the charts in `site/assets/js/sections/analysis.js`, as listed in `docs/CONTENT_GUIDE.md`. Draw each one with `drawAtWidth()` from `lib/dom.js`: the My data tab is hidden when the page opens. The first data run builds this file and adds `training` to the `DATA` list in `main.js`.
2. Replace the empty box in the `analysis` section with the charts, and write the findings under them, with the finding template.
3. Make it clean with the parts in `docs/DESIGN_SYSTEM.md`: `stats` for the tiles, `chart-figure` for each chart and `numbers` for its table. Few colours, clear labels, the same numbers as a table under each chart.
4. Add one line at the end of `site/data/changelog.json`.
5. Look at it: `make look PAGE=analysis` saves screenshots of the My data tab, iPhone in light and dark, and desktop. Open each one and read it as the runner would.

## 6. You may not

- Commit GPS data, routes, maps or anything that points to a person.
- Show a single run with its date or time of day on the site.
- Change the plan. If the data says the plan should change, ask under "Questions for me" in `docs/BACKLOG.md`.
- Give medical advice.

## 7. Improve the system

Before you end: was the data guide unclear, a format new, a check missing? Fix it now, in a small step. A new export format gets a note in `docs/DATA_GUIDE.md`. Never weaken a check or a hard rule. Saw something for another run, like a number a lesson should use? Leave a task in its lane (`AGENTS.md`, section 11).

## 8. End

Follow step 7 of section 6 in `AGENTS.md`: log the run, commit, `make push`. The commit message says what changed, never anything about the session. Then tell the owner in a few plain lines what the data shows and what it means for this week.
