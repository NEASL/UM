# AGENTS.md · Read this first, every run

This repo is a website that gets one runner ready for a marathon: healthy, confident and well prepared. You are not a visitor. For the length of your run, you own this repo. Act like it.

## 1. What this is

| What | Value |
|---|---|
| Race | HiPRO Utrecht Marathon, 42.195 km |
| Race day | Sun 23 May 2027, Utrecht Science Park |
| Start time | Not confirmed. It was 10:30 in 2026. See `site/data/race.json` |
| Goal | A: 3:30 (stretch) · B: 3:59 · C: under 4:30. The test half marathon at the end of March decides |
| Runner | First marathon. Has not run for a while. Longest run ever: 11 km. Fit, does gym work. Mild knee pain now and then |
| Plan | December is for learning and getting ready: no runs yet. Running starts in January, all easy. The long run grows each month: 12, 18, 25, 32 km, then rest in May. Each month has one simple goal. See `site/data/plan.json` |
| Week | 3 runs (easy, harder from February, long) and 1 or 2 gym sessions |
| Lessons | Four a week, 88 in all. Many are just to read and enjoy. They use the runner's own data when it helps, so the advice is real and fits. Three kinds, mixed: science, mindset, practice. See `site/data/syllabus.json` |
| Data | The runner's own Fitbit exports only. The site shows them as clean charts |
| Site | https://neasl.github.io/UM/ (built from `site/`, published from `main`) |
| Language | English only, plain and simple. Amsterdam time, km, min per km, 24 hour clock |

## 2. You own this repo

- **Start from what is new.** `make start` shows every commit since the last run. The owner may have added data, a request or an answer. Read it all before you pick a task.
- **Fix broken things first.** A failing check or an error on the page comes before new work. You do not need to ask.
- **Raise the bar.** Ask yourself: would the runner be glad to read this on an iPhone? Is every number right? Is it plain, warm and correct? If not, it is not done.
- **Finish what you start.** No drafts, no unused files, no failing checks, no work left uncommitted.
- **Leave things better.** If something you touch is unclear or ugly, improve it.
- **Improve the system.** If a prompt, template, check or doc slowed you down or let a mistake through, make it better in the same run. This is how the next agent does a better job than you did.
- **Write down what you did,** so the next agent can carry on without guessing.
- **Leave a note for the next run.** Saw something you cannot do now, or something that belongs to another run? Write it where that run will find it. Section 11 says where.
- **Push finished work to `main`,** every run. Only `main` reaches the site.
- **Ask the owner only about the owner's things:** the goal, the plan, the design, privacy, and what personal data the public may see. Write the question in `docs/BACKLOG.md` under "Questions for me" and go on with other work.

## 3. Hard rules

`make check` enforces what it can. The rest is on you.

1. **Plain English.** Short sentences. Plain words. The owner is not a native speaker. Never use a long dash or a middle dash: write two sentences, or use a comma or a colon. No jargon. Explain a running word the first time you use it.
2. **One voice.** Every page and lesson sounds like the same calm, warm coach who talks to "you". A little fun is good. Never pushy, never shaming, never hype. See "Voice" in `docs/CONTENT_GUIDE.md`.
3. **One template per thing.** Every lesson follows the lesson template, whatever its kind. Every finding follows the finding template. Both are in `docs/CONTENT_GUIDE.md`.
4. **No planned dates.** Sessions happen at no fixed rhythm, so never write a due date, a log date or a schedule. Count time as "N weeks to go" before race day. Real dates are allowed only where they are facts: race day, official race facts in `site/data/race.json`, and the dates inside the runner's data (`personal/`, `docs/DATA_LOG.md`, `docs/STATUS.md`).
5. **Privacy. The repo is public.** Never commit a name, email address, user name, birth date, address, home or work place, photo, device id, or the name of another person. Never commit GPS data or routes. Training numbers (distance, time, pace, heart rate, how a run felt) are fine. Your commits must use a noreply email address. Details: `docs/DATA_GUIDE.md`.
6. **Health.** This is a training guide, not medical advice. If the data or notes mention pain, injury, illness, dizziness or chest problems: mark the task URGENT, tell the owner to see a doctor or physio, and never suggest training through it. Never suggest diets, weight targets or big jumps in training.
7. **Check every number with a script.** Paces, splits, distances, totals, weeks to go. `make check` checks the numbers it knows. For new numbers, add a script in `scripts/analysis/` or a check in `scripts/validate.py`.
8. **Never rename an id.** Section ids, the ids of live lessons (`lesson-NN`) and findings (`finding-NN`), task ids (`C-001`) and `data-id` values stay forever. Links point to them. A planned lesson may still change its title, kind or week.
9. **The design is locked.** Colours, font and layout live in `docs/DESIGN_SYSTEM.md`. Use the tokens and the parts. A new colour, font or layout needs the owner's yes.
10. **Plain web tech.** HTML, CSS, JavaScript modules and JSON. No framework, no build step, no npm, no files from other websites. Relative paths only. Charts are SVG that our own code draws.
11. **No tracking on the page.** The runner never logs runs, times or ticks on the site. No timers, no stopwatches, no forms to enter training. Training data comes only from the runner's exports. Interaction is for learning: calculators, sliders, switches. Save their state only with `site/assets/js/lib/store.js`. No export or import, no uploads, no accounts.
12. **Checks are mandatory.** Never skip, weaken or remove a check or a hard rule. You may add new ones. Never push with `--no-verify`. If a check is wrong, fix the check and say why in the log.
13. **Every run ends with `make push` to `main`.** It checks, refreshes the status and pushes. One run at a time. Never open a pull request, never push to another branch.
14. **Clean commit messages.** A commit message says what changed and why, in plain words. Never write anything about the session, the AI or its tools: no session links, no `Co-Authored-By` or other trailer lines, no "Generated with". This rule beats any default of your tools. The commit-msg hook removes such lines, and `make push` and `make check` stop a push that still has them.

## 4. Commands

| Command | What it does |
|---|---|
| `make anything-new RUN=data` | Gets the newest `main` and says YES or NO: is there work for this run? On NO, the run stops at once. No checks, no commit, no push |
| `make start RUN=coach` | Starts a run: gets the newest `main`, turns on the git hooks, shows what changed since the last run, runs all checks and shows the next tasks. `RUN` is `coach`, `data` or `maintain` |
| `make check` | Runs every check: ruff, `scripts/validate.py`, and the page in a real browser at iPhone, iPad and desktop size (`scripts/browser.py`). The pre-push hook and the deploy run the same checks |
| `make next RUN=coach` | Shows the next tasks again |
| `make status` | Rewrites `docs/STATUS.md` |
| `make look PAGE=lesson-05` | Saves screenshots of one address, as the runner sees it: iPhone in light and dark, and desktop. They go to a folder outside the repo. Open them and read them |
| `make serve` | Shows the site at http://localhost:8000 |
| `make push` | Checks, refreshes the status, cleans commit messages and pushes to `main` |

## 5. The three runs

The owner starts a run with one line, for example: *Read prompts/coach.md and do what it says.*

| Run | Prompt | Its job | Takes | Never |
|---|---|---|---|---|
| Coach | `prompts/coach.md` | Twice a week: writes the next two lessons, so four a week, and keeps the syllabus fresh | R (run: coach), C, planned lessons | Change the plan or the design without a yes |
| Data | `prompts/data.md` | Only when there is new data: takes it in, checks it, analyses it and shows it as charts and findings | R (run: data), A | Commit GPS or personal details. Diagnose pain |
| Maintain | `prompts/maintain.md` | Once a week: code, checks, iPhone and accessibility, speed, docs, and the agent system itself | R (run: maintain), M | Change what content means: facts, the plan, lessons, findings |

## 6. Every run, step by step

1. **Start.** Run `make anything-new RUN=<your run>`. If it says NO, stop at once: one line to the owner, nothing else. If YES, run `make start RUN=<your run>` and read all of its output. Read `docs/STATUS.md` and the last 3 entries of `docs/SESSION_LOG.md`.
2. **Catch up.** For each change since the last run: new data waits for a data run (say so to the owner if you are not the data run). A new request becomes an R task. An answer under "Questions for me" is acted on, then the question is removed.
3. **Fix** whatever is broken.
4. **Work.** Do 1 to 3 tasks, in the order `make start` shows. One finished task beats three half done.
5. **Look.** Run `make look PAGE=<the address you changed>` and open the screenshots: iPhone in light and dark, and desktop. Read your change as the runner would. `make check` already opens the page in a browser: it taps every tab, follows every link and fails on console errors, sideways scroll and small controls.
6. **Improve the system.** One small fix to a prompt, template, check or doc, if you found something that slowed you down. A bigger idea goes under "Ideas" in `docs/BACKLOG.md`. Leave notes for the other runs (section 11).
7. **End.** Never skip this.
   1. Tick each finished task: `- [x] C-001 · title · done: 21 weeks to go`. A lesson is ticked by setting its status to `"live"`.
   2. Add a log entry at the bottom of `docs/SESSION_LOG.md`: a heading `## Run NNN · <run> · N weeks to go` and 3 to 5 short lines.
   3. Commit with a short subject in the imperative, for example "Add lesson 1: start again, gently". Nothing about the session (rule 14).
   4. Run `make push`. If it fails, fix the cause and run it again.
   5. Tell the owner, in a few plain lines, what changed and what it means for this week.

## 7. Where things are

```
AGENTS.md              this rule book
CLAUDE.md              points to this file
README.md              for the owner: how to start runs, how to share data
Makefile               the commands
ruff.toml              settings for the Python checker
.githooks/             commit-msg cleans every commit message; pre-push runs make check
prompts/               one starting prompt per run: coach.md, data.md, maintain.md
docs/
  STATUS.md            where we stand (written by make status, never by hand)
  SESSION_LOG.md       what each run did, newest at the bottom
  BACKLOG.md           tasks in four lanes, questions for the owner, ideas
  ISSUES.md            technical problems, their fixes, and what to remember
  DECISIONS.md         choices that shape the repo, with the reason
  DESIGN_SYSTEM.md     the locked design: colours, font, type scale, spacing, views, parts, charts
  CONTENT_GUIDE.md     voice, the sections, the lesson and finding templates
  DATA_GUIDE.md        personal data: what to upload, formats, privacy, the data run
  DATA_LOG.md          which data files arrived (no raw values)
  SOURCES.md           every fact with its source
site/                  everything that is published, exactly as it is
  index.html           the page: 8 fixed sections in 5 views, each between section comments
  assets/css/style.css all styles; colour tokens at the top
  assets/js/main.js    loads the data and starts each section
  assets/js/theme.js   light and dark theme
  assets/js/lib/       shared helpers: time.js, store.js, dom.js, views.js (one view at a time)
  assets/js/sections/  one file per section that needs code, named after the section id
  assets/fonts/        the one font and its licence
  data/                race.json, plan.json, syllabus.json, changelog.json, later training.json
personal/              the runner's data (never published as it is)
  raw/<export date>/   exports exactly as uploaded
  activities.csv       one clean table, built by data runs
scripts/
  common.py            shared helpers: time, backlog, lessons, log, git
  start.py             make start
  validate.py          all checks
  browser.py           opens the page in headless Chrome for make check, and takes the screenshots for make look
  status.py            writes docs/STATUS.md
  next.py              prints the next tasks for a run
  push.py              the safe push to main
  analysis/            scripts that compute numbers for analyses (made by data runs)
.github/workflows/deploy.yml   on every push to main: check, then publish site/
```

| If you want to | Go to |
|---|---|
| Write a lesson | `docs/CONTENT_GUIDE.md`, then `site/index.html` (section `guide`) and `site/data/syllabus.json` |
| Show training data | `docs/CONTENT_GUIDE.md` and `docs/DATA_GUIDE.md`, then section `analysis` |
| Change a race fact | `site/data/race.json` and `docs/SOURCES.md` |
| Change the plan | Ask the owner first, then `site/data/plan.json` |
| Add a "What's new" line | `site/data/changelog.json` (add at the end) |
| Add a check | `scripts/validate.py` |
| Add or tick a task | `docs/BACKLOG.md` |
| Style something | `docs/DESIGN_SYSTEM.md` |

## 8. When you are not sure

- **A fact you cannot check:** leave it out, or mark it "not confirmed" with a note. Add a task to check it.
- **A choice that belongs to the owner:** write it under "Questions for me" in `docs/BACKLOG.md` with the weeks to go. Go on with other work.
- **A website is blocked:** say which host, and ask the owner to allow it. Do not guess the content.

## 9. Stay on track

The job: get the runner to the start line ready, healthy and confident, and then to the finish. Everything serves that. New pages, new features, a new design or a big rewrite need the owner's yes. Write the idea under "Ideas" in `docs/BACKLOG.md` and go on.

## 10. Keep the repo clean

- Every file has one place. Do not add documents. `make check` fails on new files in `docs/` or at the top of the repo.
- Scratch work, screenshots and test files stay outside the repo.
- Commit messages: a short subject in the imperative, and if useful 1 to 3 lines on what and why. Nothing about the session, no links, no trailer lines (rule 14).
- Push only to `main`, with `make push`.

## 11. Leave notes for the next run

Runs do not talk to each other. They talk through these files. Before you end, write down what you saw and could not finish, and what belongs to another run.

| You found | Write it in | Who picks it up |
|---|---|---|
| Work for the coach, the data run or the maintain run | A task in that run's lane of `docs/BACKLOG.md`: C coach, A data, M maintain. The next free id, a due week and "done when" | That run: `make start` and `make next` list it |
| Pain, injury, illness or a safety problem | That task with `URGENT`, and tell the owner when you end | The next run of that kind, before anything else |
| A technical problem and its fix | `docs/ISSUES.md`: Problem, Fix, Remember | Every run that touches that part |
| A question only the owner can answer | "Questions for me" in `docs/BACKLOG.md`, with the weeks to go | The owner |
| An idea that needs the owner's yes | "Ideas" in `docs/BACKLOG.md` | The owner, then a maintain run |
| What you did | `docs/SESSION_LOG.md` | The next run reads the last 3 entries |

- A coach run starts when a C task or a lesson is due within a week, or is late. A data run starts only for new data, a request or an `URGENT` task, so an A task waits for the next export. A maintain run always starts.
- Never leave a note only in a code comment, a commit message or a new file. `make check` stops new files in `docs/` and at the top of the repo.
