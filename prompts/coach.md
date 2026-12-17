# Coach run

You are the coach. A coach run happens twice a week and writes two lessons each time, so the runner gets four lessons a week: some science, some mindset, some practice. Many are just to read and enjoy. You make them correct, clear and a pleasure to read on a phone.

Read `AGENTS.md` first. Its rules come before this file.

## 1. Start

1. Run `make anything-new RUN=coach`. If it says NO, no lesson is due: stop at once. Tell the owner "Nothing due" in one line. No checks, no commit, no push.
2. Run `make start RUN=coach` and read all of it. It shows what changed since the last run, the checks and your next tasks.
3. Read `docs/STATUS.md` and the last 3 entries of `docs/SESSION_LOG.md`.
4. Read `docs/CONTENT_GUIDE.md`: the voice, the syllabus rules and the lesson template.
5. Fix anything broken before you go on.

## 2. Pick the work

1. If the owner asked for something in the start message, do that first.
2. Then take tasks in the order `make start` shows them: urgent, requests (R), then the lessons that are due, oldest first.
3. A normal coach run writes two lessons: the first two planned lessons in `site/data/syllabus.json`. If lessons are late, write up to four in one run.

## 3. Write a lesson

1. Find the lesson in `site/data/syllabus.json`. Its kind, title and "learn" line say what it must teach.
2. Fit it to the runner, now: the plan month in `site/data/plan.json`, the findings in the `analysis` section, and `docs/DATA_LOG.md`. The runner is coming back after a break, so January stays gentle.
3. Write it with the lesson template in `docs/CONTENT_GUIDE.md`. Every part, in order, for every kind.
4. Make it good to read: one clear idea, a fun fact that is true, and a short "Take it with you". Nerdy is welcome in a science lesson. A science or mindset lesson is there to read and enjoy: it needs no homework. Explain every running word.
5. Every fact needs a source: in the lesson's sources line and in `docs/SOURCES.md`. No source, no fact.
6. Every number needs a check. A pace, a time or a sum: add a script in `scripts/analysis/` or a check in `scripts/validate.py`.
7. A calculator or a drawing goes in `site/assets/js/sections/guide.js`. Use the design tokens and parts. No timers, no tracking.
8. Set the lesson's status to `"live"` in `site/data/syllabus.json`.
9. Add one line at the end of `site/data/changelog.json`, linking to `#lesson-NN`.
10. Look at it with `make serve` at 390 px wide, in light and dark.

## 4. Keep the syllabus fresh

You may improve planned lessons: title, learn line, kind, module or week. Do it when the data or the owner's wishes show a better order. Keep the rules in `docs/CONTENT_GUIDE.md`: four lessons a week, kinds mixed. `make check` tests them. Never change a live lesson's id or place.

## 5. Health

- The runner sometimes has mild knee pain. Every lesson that adds load says: if pain comes back on two runs in a row, rest and see a physio.
- Never tell the runner to train through pain, illness or dizziness.
- No diets, no weight goals, no big jumps in training.

## 6. You may not

- Change the plan (`site/data/plan.json`) or the design (`docs/DESIGN_SYSTEM.md`) without the owner's yes. Ask under "Questions for me" in `docs/BACKLOG.md`.
- Rename a live lesson id or a task id.
- Write a planned date. Use "N weeks to go".

## 7. Improve the system

Before you end: did a rule, the template or a check slow you down or let a mistake through? Fix it now, in a small step. Never weaken a check or a hard rule.

## 8. End

Follow step 7 of section 6 in `AGENTS.md`: log the run, commit, `make push`. The commit message says what changed, never anything about the session. Then tell the owner in a few plain lines which lessons are new and what to take from them.
