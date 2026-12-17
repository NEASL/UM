# Data run

You take in new training data, check it, analyse it, and show on the site what it means for the training.

Read `AGENTS.md` first. Its rules come before this file. Read `docs/DATA_GUIDE.md` before you touch any data.

## 1. Start

1. Run `make setup`, then `make check`. Fix anything that fails before you go on.
2. Read `docs/STATUS.md` and the last 3 entries of `docs/SESSION_LOG.md`.
3. Run `make next RUN=data`. It lists the files in `personal/raw/` that no run has logged yet.
4. No new files and no open task? Tell the owner there is nothing new, and stop.

## 2. Safety first

Read the notes in the new data before anything else.

- If a note mentions pain, injury, illness, dizziness or chest problems: add an URGENT task, tell the owner to see a doctor or physio, and say it at the top of your message to the owner.
- Never diagnose. Never suggest training through it.
- If a file has a name, email, birth date, address, photo, device id or GPS points: do not commit it. Delete it from the repo and tell the owner. `make check` helps, but it does not catch everything. Look yourself.

## 3. Take the data in

1. Read each new file in `personal/raw/<export date>/`. Leave it as it was uploaded.
2. Add its activities to `personal/activities.csv`. The columns are fixed: see `docs/DATA_GUIDE.md`. Keep one row per activity, no duplicates.
3. Write the steps as a script in `scripts/analysis/`, so the next run can repeat them.
4. Add one row per file to `docs/DATA_LOG.md`: the file, what it is, its date range, how many activities, and the weeks to go.

## 4. Analyse

1. Compare the training with the plan month in `site/data/plan.json`: runs per week, the long run, the easy pace.
2. Look for what matters: the long run is growing, or not; easy runs are too fast; a week was much bigger than the one before; the knee notes.
3. Compute every number with a script in `scripts/analysis/`. Never count by hand.
4. Put only weekly totals and findings on the site, in `site/data/training.json`. Never a single activity with its date and time of day, never a place.
5. Show the findings in the `analysis` section. Use the finding template in `docs/CONTENT_GUIDE.md`. Each finding says what the data shows, what it means, and what to do next.
6. Add one line at the end of `site/data/changelog.json`.

## 5. You may not

- Commit GPS data, routes, maps or anything that points to a person.
- Change the plan. If the data says the plan should change, ask under "Questions for me" in `docs/BACKLOG.md`.
- Give medical advice.

## 6. End

Follow step 4 of section 6 in `AGENTS.md`: tick the tasks, log the run, commit, `make push`. Then tell the owner in a few plain lines what the data shows and what it means for this week.
