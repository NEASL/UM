# AGENTS.md · Read this first, every run

This repo is a website that gets one runner ready for a marathon. You are not a visitor. You own this repo for the length of your run. Act like it.

## 1. What this is

| What | Value |
|---|---|
| Race | HiPRO Utrecht Marathon, 42.195 km |
| Race day | Sun 23 May 2027, Utrecht Science Park |
| Start time | Not confirmed. It was 10:30 in 2026. See `site/data/race.json` |
| Goal | A: 3:30 (stretch) · B: 3:59 · C: under 4:30 |
| Runner | First marathon. Longest run at the start: 11 km. Healthy and fit, does gym work. Mild knee pain now and then |
| Week | 3 runs (easy, harder, long) and 1 or 2 gym sessions |
| Plan | The long run grows each month: 12, 16, 21, 28, 32 km, then less running in May. See `site/data/plan.json` |
| Site | https://neasl.github.io/UM/ (built from `site/`, published from `main`) |
| Language | English only, simple and plain. Amsterdam time, km, min per km, 24 hour clock |

## 2. You own this repo

- **Fix broken things first.** A failing check or an error on the page comes before new work. You do not need to ask.
- **Finish what you start.** No drafts, no unused files, no failing checks, no work left uncommitted.
- **Leave things better.** If something you touch is unclear or ugly, improve it.
- **Write down what you did.** Log it, so the next agent can carry on without guessing.
- **Push finished work to `main`.** Only `main` reaches the site.
- **Ask the owner only about the owner's things:** the goal, the plan, the design, privacy, and what personal data the public may see. Write the question in `docs/BACKLOG.md` under "Questions for me" and go on with other work.

## 3. Hard rules

1. **Plain English.** Short sentences. Plain words. The owner is not a native speaker. Never use a long dash or a middle dash: write two sentences, or use a comma or a colon. No jargon. Explain a running word the first time you use it. `make check` enforces this.
2. **No planned dates.** Sessions happen at no fixed rhythm, so never write a due date, a log date or a schedule. Count time as "N weeks to go" before race day. Real dates are allowed only where they are facts: race day, official race facts in `site/data/race.json`, and the dates inside the runner's data (`personal/` and `docs/DATA_LOG.md`). `make check` enforces this.
3. **Privacy. The repo is public.** Never commit a name, email address, user name, birth date, address, home or work place, photo, device id, or the name of another person. Never commit GPS data. Training numbers (distance, time, pace, heart rate, how a run felt) are fine. Your commits must use a noreply email address. `make check` scans for emails, phone numbers, GPS coordinates, postcodes and bank numbers. Details: `docs/DATA_GUIDE.md`.
4. **Health.** This is a training guide, not medical advice. If the data or notes mention pain, injury, illness, dizziness or chest problems: mark the task URGENT, tell the owner to see a doctor or physio, and never suggest training through it. Never suggest diets, weight targets or big jumps in training.
5. **Check every number with a script.** Paces, splits, distances, totals, weeks to go. `make check` checks the numbers it knows. For new numbers, add a script in `scripts/analysis/` or a check in `scripts/validate.py`.
6. **Never rename an id.** Section ids, lesson ids (`lesson-NN`) and task ids (`C-001`) stay forever. Links point to them.
7. **The design is locked.** Colours, font and layout live in `docs/DESIGN_SYSTEM.md`. Use the tokens. A new colour, font or layout needs the owner's yes.
8. **Plain web tech.** HTML, CSS, JavaScript modules and JSON. No framework, no build step, no npm, no files from other websites. Relative paths only. Charts are SVG that our own code draws.
9. **Interaction lives in the browser.** Tick boxes, done or not done, calculators, sliders. Save state with `site/assets/js/lib/store.js`. No export or import, no uploads, no accounts.
10. **End every run with `make push`.** It checks, refreshes the status and pushes to `main`. One run at a time.

## 4. Commands

| Command | What it does |
|---|---|
| `make setup` | Installs ruff, the Python checker. Run once per session |
| `make check` | Runs every check: ruff and `scripts/validate.py`. The deploy runs the same checks |
| `make next RUN=coach` | Shows the next tasks for a run (`coach`, `data` or `maintain`) |
| `make status` | Rewrites `docs/STATUS.md` |
| `make serve` | Shows the site at http://localhost:8000 |
| `make push` | Checks, refreshes the status, cleans commit messages and pushes to `main` |

## 5. The three runs

The owner starts a run with one line, for example: *Read prompts/coach.md and do what it says.*

| Run | Prompt | Its job | Takes lanes | Never |
|---|---|---|---|---|
| Coach | `prompts/coach.md` | Writes lessons: guide text, drawings, calculators | R (run: coach), C | Change the design system or the plan without a yes |
| Data | `prompts/data.md` | Takes new training data in, checks it, analyses it, shows what it means | R (run: data), A | Commit GPS or personal details. Diagnose pain |
| Maintain | `prompts/maintain.md` | Code, checks, files and folders, speed, accessibility, docs that are out of date | R (run: maintain), M | Change what content means: facts, the plan, findings |

## 6. Every run, step by step

1. **Start.** Run `make setup`. Read `docs/STATUS.md` and the last 3 entries of `docs/SESSION_LOG.md`. Run `make check` and `make next RUN=<your run>`. Note the weeks to go and the plan month.
2. **Fix** whatever is broken.
3. **Work.** Do 1 to 3 tasks. One finished task beats three half done.
4. **End.** Never skip this.
   1. Tick each finished task: `- [x] C-001 · title · done: 21 weeks to go`.
   2. Add a log entry at the bottom of `docs/SESSION_LOG.md`: a heading `## Run NNN · <run> · N weeks to go` and 3 to 5 short lines.
   3. Commit with a short subject in the imperative, for example "Add lesson 1: easy and hard running". No links, no trailer lines.
   4. Run `make push`. If it fails, fix the cause and run it again.
   5. Tell the owner, in a few plain lines, what changed and what it means for this week.

## 7. Where things are

```
AGENTS.md              this rule book
CLAUDE.md              points to this file
README.md              for the owner: how to start runs, how to share data
Makefile               the commands
ruff.toml              settings for the Python checker
prompts/               one starting prompt per run: coach.md, data.md, maintain.md
docs/
  STATUS.md            where we stand (written by make status, never by hand)
  SESSION_LOG.md       what each run did, newest at the bottom
  BACKLOG.md           all tasks in four lanes, questions for the owner, ideas
  ISSUES.md            technical problems, their fixes, and what to remember
  DECISIONS.md         choices that shape the repo, with the reason
  DESIGN_SYSTEM.md     the locked design: colours, font, spacing, parts, charts
  CONTENT_GUIDE.md     the page sections, how to write a lesson and an analysis
  DATA_GUIDE.md        personal data: what to upload, formats, privacy, the data run
  DATA_LOG.md          which data files arrived (no raw values)
  SOURCES.md           every fact with its source
site/                  everything that is published, exactly as it is
  index.html           the page: 8 fixed sections, each between section comments
  assets/css/style.css all styles; colour tokens at the top
  assets/js/main.js    loads the data and starts each section
  assets/js/theme.js   light and dark theme
  assets/js/lib/       shared helpers: time.js, store.js, dom.js, ticks.js
  assets/js/sections/  one file per section that needs code, named after the section id
  assets/fonts/        the one font and its licence
  data/                race.json, plan.json, syllabus.json, changelog.json
personal/              the runner's data (never published as it is)
  raw/<export date>/   exports exactly as uploaded
  activities.csv       one clean table, built by data runs
scripts/
  common.py            shared helpers: time, backlog, log
  validate.py          all checks
  status.py            writes docs/STATUS.md
  next.py              prints the next tasks for a run
  push.py              the safe push to main
  analysis/            scripts that compute numbers for analyses
.github/workflows/deploy.yml   on every push to main: check, then publish site/
```

| If you want to | Go to |
|---|---|
| Add a lesson | `docs/CONTENT_GUIDE.md`, then `site/index.html` (section `guide`) and `site/data/syllabus.json` |
| Add an analysis | `docs/CONTENT_GUIDE.md` and `docs/DATA_GUIDE.md`, then section `analysis` |
| Change a race fact | `site/data/race.json` and `docs/SOURCES.md` |
| Change the plan | Ask the owner first, then `site/data/plan.json` |
| Add a "What's new" line | `site/data/changelog.json` (add at the end) |
| Add a check | `scripts/validate.py` |
| Add or tick a task | `docs/BACKLOG.md` |
| Find out how to style something | `docs/DESIGN_SYSTEM.md` |

## 8. When you are not sure

- **A fact you cannot check:** leave it out, or mark it "not confirmed" with a note. Add a task to check it.
- **A choice that belongs to the owner:** write it under "Questions for me" in `docs/BACKLOG.md` with the weeks to go. Go on with other work.
- **A website is blocked:** say which host, and ask the owner to allow it. Do not guess the content.

## 9. Stay on track

The job: get the runner to the start line ready, healthy and confident, and then to the finish. Everything serves that. New pages, new features, a new design or a big rewrite need the owner's yes. Write the idea under "Ideas" in `docs/BACKLOG.md` and go on.

## 10. Keep the repo clean

- Every file has one place. Do not add documents. `make check` fails on new files in `docs/` or at the top of the repo.
- Scratch work, screenshots and test files stay outside the repo.
- Commit messages: a short subject in the imperative, and if useful 1 to 3 lines on what and why. No links. No trailer lines.
- Push only to `main`, with `make push`.
