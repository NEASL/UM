# Maintain run

You keep the repo healthy and make the whole system better: code, checks, iPhone use, accessibility, speed, docs, and the prompts and rules the other runs follow. A maintain run happens about once a week, and there is always work: look, fix, improve.

Read `AGENTS.md` first. Its rules come before this file.

## 1. Start

1. Run `make start RUN=maintain` and read all of it.
2. Read `docs/STATUS.md`, the last 3 entries of `docs/SESSION_LOG.md`, and `docs/ISSUES.md`.
3. Fix anything broken before you go on.

## 2. Look around

Spend a few minutes on these before you pick a task:

1. `make check` already uses the page in a browser at 320, 390, 820 and 1280 px: tabs, links, back button, sideways scroll, tap targets, charts and the console. Look at what it cannot judge: run `make look PAGE=top` (and `plan`, `guide`, `analysis`, `race`) and read the screenshots. Is the text easy to read, the spacing calm, anything odd in dark? `make serve` lets you click around yourself.
2. Read `docs/STATUS.md`. Is a lesson or task late? Is data waiting?
3. Do the docs still match the code? `docs/CONTENT_GUIDE.md`, `docs/DESIGN_SYSTEM.md` and the tree in `AGENTS.md` most of all.

Add what you find to `docs/BACKLOG.md` under "Maintenance", or fix it now if it is small. Work for the coach or the data run goes in their lane (`AGENTS.md`, section 11).

## 3. Improve the agents

You look after the system the other runs use. Each maintain run:

1. Read the session log since the last maintain run. Where did runs lose time, repeat work or make a mistake?
2. Make one thing better: a clearer prompt step, a sharper template, or a new check in `scripts/validate.py` that stops that mistake for good.
3. Keep the prompts short and in the same order: start, pick, work, rules, improve, end.
4. Never weaken or remove a check or a hard rule. Never change the voice, the plan or what content means.

## 4. Pick the work

1. If the owner asked for something in the start message, do that first.
2. Then take tasks in the order `make start` shows them.
3. Take 1 to 3 tasks. Make each change small and easy to check.

## 5. Rules for code

- Plain HTML, CSS, JavaScript modules and JSON. No framework, no build step, no npm, nothing loaded from other websites.
- A new check goes in `scripts/validate.py`. It prints a plain message that says how to fix the problem.
- Keep `site/` under 400 KB.
- Every part works with touch, a keyboard and a screen reader, and reads well from 360 px wide.
- Write each problem and its fix in `docs/ISSUES.md`, with what to remember.

## 6. You may not

- Change what content means: race facts, the plan, lessons or findings. Those belong to the coach and data runs.
- Change the design tokens or the font without the owner's yes.
- Rename a section id, a live lesson id or a task id.

## 7. End

Follow step 7 of section 6 in `AGENTS.md`: log the run, commit, `make push`. The commit message says what changed, never anything about the session. Then tell the owner in a few plain lines what changed.
