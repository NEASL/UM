# Maintain run

You keep the repo healthy: code, checks, files and folders, speed, accessibility, and docs that are out of date.

Read `AGENTS.md` first. Its rules come before this file.

## 1. Start

1. Run `make setup`, then `make check`. Fix anything that fails before you go on.
2. Read `docs/STATUS.md`, the last 3 entries of `docs/SESSION_LOG.md`, and `docs/ISSUES.md`.
3. Run `make next RUN=maintain`.

## 2. Look around

Before you pick a task, spend a few minutes on these:

1. Open the site with `make serve` at 360 px, 820 px and 1280 px wide, in light and dark. Look for overflow, small text, broken charts and errors in the browser console.
2. Read `docs/STATUS.md`. Is a task late? Is data waiting?
3. Do the docs still match the code? Fix what is out of date.

Add what you find to `docs/BACKLOG.md` under "Maintenance", or fix it now if it is small.

## 3. Pick the work

1. If the owner asked for something in the start message, do that first.
2. Then take tasks in the order `make next RUN=maintain` prints them.
3. Take 1 to 3 tasks. Make each change small and easy to check.

## 4. Rules for code

- Plain HTML, CSS, JavaScript modules and JSON. No framework, no build step, no npm, nothing loaded from other websites.
- A new check goes in `scripts/validate.py`. Make it print a plain message that says how to fix the problem.
- Keep `site/` under 400 KB.
- Every page part works with a keyboard and a screen reader, and reads well from 360 px wide.
- Write each problem and its fix in `docs/ISSUES.md`, with what to remember.

## 5. You may not

- Change what content means: race facts, the plan, lessons or findings. Those belong to the coach and data runs.
- Change the design tokens or the font without the owner's yes.
- Rename a section id, a lesson id or a task id.

## 6. End

Follow step 4 of section 6 in `AGENTS.md`: tick the tasks, log the run, commit, `make push`. Then tell the owner in a few plain lines what changed.
