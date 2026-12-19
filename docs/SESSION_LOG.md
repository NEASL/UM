# Session log

What each run did, newest at the bottom. Add an entry at the end of every run.

The heading is `## Run NNN · <coach, data or maintain> · N weeks to go`, then 3 to 5 short lines. Never a date.

## Run 001 · maintain · 22 weeks to go

- Built the site (8 sections, design "Calm Coach") and wrote the rules, the three run prompts, the docs and a backlog with 13 lessons.
- Added the checks (ruff and scripts/validate.py), the safe push (make push) and the deploy to GitHub Pages.
- Checked the race facts on the official website. The start time and the course for 2027 are not out yet.
- The first deploy stopped: Pages must be set to build from GitHub Actions (see docs/ISSUES.md).
- Next: the coach run writes lesson 1. The data run waits for the first export.

## Run 002 · maintain · 22 weeks to go

- Made the plan gentler after a break: long runs of 8, 12, 18, 25 and 32 km, and easy runs only in January.
- Planned 44 lessons, two a week, mixing science, mindset and practice, with one lesson template that make check enforces.
- Took all tracking out of the page: no clock, no tick boxes. The iPhone layout was checked from 320 px wide.
- Added make start (newest main, changes since the last run, checks, next tasks) and a pre-push hook that runs make check.
- Wrote the voice guide, the chart plan for the runner's data, and the rule that every run improves the agent system.

## Run 003 · maintain · 22 weeks to go

- Added hard rule 14: a commit message never says anything about the session, the AI or its tools.
- A commit-msg hook now cleans every message. make push and make check stop a push that still has such a line.
- Added make anything-new: a scheduled run with nothing to do stops at once. Coach and maintain run weekly.
- Tested the whole start of a run in a fresh copy: new data from the owner, the hooks and the checks.

## Run 004 · maintain · 22 weeks to go

- Coach runs twice a week now and writes one lesson each time, so the runner still gets two lessons a week.
- Data runs once a week and maintain runs once a week. The coach and data runs stop at once when there is nothing to do.

## Run 005 · maintain · 22 weeks to go

- Four lessons a week now, 88 in all: the coach runs twice a week and writes two each time. Many lessons are just to read and enjoy.
- The last lesson part is now "Take it with you": homework only in practice lessons. make check tests the new part.
- The race-week section and task C-002 now point to lessons 79 and 82.
- The one time Pages setup left the README: the site is live.

## Run 006 · maintain · 22 weeks to go

- The plan starts in January: December is for learning and getting ready, with its own week on the page. Real running starts in January.
- Each month has one short, simple goal. make check keeps it to 14 words and checks the learning month.
- Lessons now use the runner's own data when it helps, and stay realistic: the coach and data prompts, the template and the rules say how.
- The first 12 lessons are in a new order: no running lessons before January. A-002 now checks the first two weeks of running.

## Run 007 · maintain · 22 weeks to go

- New design "Calm and clear", with the owner's yes: the Inter font, six text sizes, three weights, space in steps of 4 px, warm colours and thin lines instead of boxes.
- The page has five views now: Today, Plan, Lessons, My data and Race. A tab bar at the bottom on an iPhone, tabs in the header from 720 px. Old links, the back button, print and the page without JavaScript all work.
- A ready lesson opens as a reading page. It was designed with a sample lesson in a scratch copy, which was not committed.
- make check now tests the views, the type scale, the weights, the spacing and the font preload. Two new entries in docs/ISSUES.md.
- Tested in Chromium only. M-002 (Safari's engine) matters more now; M-006 watches the 400 KB limit.

## Run 008 · maintain · 22 weeks to go

- Got the agent system ready for the coming runs. AGENTS.md section 11 says where each run leaves notes for the others: tasks in the right lane, issues, questions and ideas.
- The coach and data prompts now read the "Remember" lines in docs/ISSUES.md, and say how to hand off what they see.
- One helper, drawAtWidth() in lib/dom.js, draws every chart at the right width, also in a hidden tab. make check stops a chart drawn without it.
- A calculator part (calc) for lessons, ready for the pace calculator in lesson 28.
- A full data run and a calculator were tested in a scratch copy, not committed: tiles, charts, tables and a finding fit the new design.

## Run 009 · maintain · 22 weeks to go

- M-001 is done. `make check` now opens the page in headless Chrome at 390, 320, 820 and 1280 px, in light and dark. It taps every tab and follows every link like the runner would.
- It fails on console errors, sideways scroll, controls under 44 px, charts drawn at the wrong size and a countdown that differs from `scripts/common.py`. Each check was proven by planting the fault in a scratch copy.
- It found a real bug, now fixed: a link cut short, like `#%E0%A4%A`, left the page blank.
- `make look PAGE=lesson-05` saves screenshots for a run to read before it ends. AGENTS.md and the three prompts use it now.
- iPhone: hover colours only show with a mouse, and the countdown date no longer depends on how a language writes dates. No WebKit here, so M-002 stays open (docs/ISSUES.md).
