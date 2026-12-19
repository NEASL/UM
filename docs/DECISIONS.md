# Decisions

Choices that shape this repo, with the reason. Change one only with the owner's yes, and add a new entry that says what changed.

## How the work is done

1. **Three runs, each with its own prompt.** Coach writes lessons. Data takes data in **and** analyses it. Maintain looks after the code and files. Reason: each run has one clear job and one place to start.
2. **The data run does the analysis**, not the coach. Reason: the run that reads the data knows it best, and new data or a new insight is what starts an analysis.
3. **Every run pushes to `main`**, through `make push`, after all checks pass. Reason: only `main` reaches the site, and the checks stop broken work.
4. **Checks are scripts.** Ruff for Python, `scripts/validate.py` for the rest: links, structure, design tokens, contrast, numbers, wording, dates and privacy. The deploy runs the same checks. Reason: the owner cannot review every change.

## Time

5. **No planned dates.** The only stored date is race day, plus real dates inside the runner's data. Time is written as "N weeks to go". Reason: how often runs happen is not decided, so any planned date would soon be wrong.
6. **A week to go runs Monday to Sunday**, because race day is a Sunday. Weeks to go = full days to race day divided by 7, rounded down.
7. **Amsterdam time, 24 hour clock, km and min per km.** Times are compared in UTC inside the code.

## Privacy

8. **The repo is public and holds no personal details.** Training numbers are fine. Names, emails, birth dates, addresses, places, photos, device ids, other people and GPS data are never committed. Reason: free GitHub Pages needs a public repo.
9. **Exports go to `personal/raw/<export date>/`**, exactly as uploaded, workout files only. There is no inbox folder. Route files (GPX, TCX, FIT) are blocked by `make check`.
10. **The site shows weekly totals and findings, never a single run with its date and time.** Reason: single runs with times show when a person is out, and where they tend to be.
11. **No list of private words in the repo, not even hashed.** Reason: a list of names in a public repo leaks them, and a short name can be found from its hash by trying a dictionary. The scan looks for patterns (emails, phone numbers, GPS points, postcodes, bank numbers) instead.
12. **Search engines are asked not to list the site** (`noindex` and `robots.txt`).

## The site

13. **Plain HTML, CSS, JavaScript modules and JSON.** No framework, no build step, no npm, nothing loaded from other websites. Reason: it keeps working for years with no upkeep.
14. **No tracking on the page.** The owner will never log runs, times or ticks on the site, so there are no timers, no clock, no tick boxes and no forms. Training data comes only from the owner's exports and is shown as clean charts. Interaction is for learning: calculators, sliders, switches, saved in this browser only. No export, import, uploads or accounts. (Changed at 22 weeks to go: the first version had tick boxes and a live clock.)
15. **Design B, "Calm Coach".** Calm colours, one readable font, big numbers, cards. Light and dark themes. Made more modern and easier to read than the first draft. (Changed at 22 weeks to go: replaced by design C, "Calm and clear". See decision 36.)
16. **One font: Inter**, self hosted. Reason: it is clean, modern and easy to read on a screen, its numbers line up, and it is free (SIL Open Font License). Its optical size gives big numbers and titles finer shapes. (Changed at 22 weeks to go: it was Atkinson Hyperlegible Next. That font is easy to read, but its zero has a line through it and its letters looked busy next to big, calm numbers.)
17. **Eight fixed sections.** Their ids never change, because links point to them. Since 22 weeks to go they are grouped in five views (decision 37).

## The plan

18. **The long run grows each month: 12, 18, 25, 32 km from January to April, then rest in May.** The owner's first idea was 10, 20 and 30 km in January, February and March. The coach made the steps smaller, added a test half marathon at the end of March, a peak in April and a lighter May. Reason: a first marathon needs slow, safe growth. (Changed at 22 weeks to go: the owner has not run for a while and wants a gentle January, so December and January start lower. Changed again at 22 weeks to go: the plan starts in January, so December has no runs.)
19. **Three runs a week** and 1 or 2 gym sessions, from January. December is for learning, gym and walks, with no runs. January has easy runs only. The harder run starts in February. Every third or fourth week is lighter.
20. **Goals: A 3:30 (stretch), B 3:59, C under 4:30.** The test half marathon in March decides which goal to race for.

## Writing

21. **Plain English for a non native reader.** Short sentences, no jargon, no long or middle dashes. A list of banned words lives in `scripts/validate.py`. Running words are explained the first time.

## The repo history

22. **The first commit stays as it is.** It shows the owner's personal email as its author. The owner chose not to rewrite the history (22 weeks to go). Every later commit uses a noreply address, and `make push` stops any commit that does not.

## Lessons

23. **Four lessons a week, 88 in all**, from 21 weeks to go to race week. Reason: the owner wants a steady, rich syllabus, and many lessons are just to read and enjoy. `make check` keeps it at four a week. (Changed at 22 weeks to go: it was two a week.)
24. **Three kinds of lesson, mixed: science, mindset and practice.** Science can be nerdy. Mindset gives a tool for the head. Practice is the coach's pick of what to do. Never three of one kind in a row. Reason: the owner asked for this mix.
25. **One template for every lesson**, whatever its kind: in short, how it works, did you know, what it means for you, take it with you, sources. "Take it with you" asks for action only in a practice lesson. `make check` enforces it. Reason: the same shape every time makes lessons easy to read and the voice stays the same.
26. **The syllabus is the coach's task list.** Planned lessons are tasks; there is no copy in the backlog. Reason: one place for each thing.

## The agents

27. **Agents own the repo and improve the system.** Each run may sharpen a prompt, template or check. The maintain run reviews the agent system on purpose. Reason: each run should leave the next one better off.
28. **Checks are mandatory, everywhere.** `make start` turns on a pre-push hook that runs `make check`, `make push` runs it, and the deploy runs it again. Checks and hard rules may be added, never weakened or removed. Reason: the repo is public, so a mistake must be stopped before it is pushed.
29. **Every run starts with `make start`**, which gets the newest `main` and shows every commit since the last run. Reason: the owner adds data and requests between runs, and no run may miss them.
30. **iPhone first.** The page is built and tested for an iPhone in one hand, then tablet and desktop.
31. **Commit messages never mention the session, the AI or its tools.** No session links, no `Co-Authored-By`, no "Generated with". The owner asked for this. A commit-msg hook cleans each message, and `make push` and `make check` refuse a commit that still has such a line.
32. **Runs stop at once when there is nothing to do.** `make anything-new` says YES or NO first. A data run only works when there is new data or a request. A coach run only works when lessons are due. Reason: the runs are scheduled, and a run with nothing to do should cost nothing.
33. **Rhythm: coach on Monday and Thursday nights (two lessons each time), data on Friday, maintain on Sunday.** The data run stops at once when there is no new data. Reason: the owner's choice.
34. **The plan starts in January. December is for learning.** Lessons start in December; real running starts in January. Each month has one clean, simple goal, and `make check` keeps it short. Reason: the owner's choice.
35. **Lessons use the runner's own data when it helps.** A lesson on pace, distance, heart rate, the long run, the goals or the race uses the real numbers from `training.json` and the findings. If the runner is behind the plan, the lesson gives the safe next step, never "catch up". Reason: the owner wants lessons that fit them and are realistic.

## The design

36. **Design C, "Calm and clear".** The owner said yes to a full redesign at 22 weeks to go, because the old page felt busy: 13 text sizes, a lot of bold, boxes in boxes. The new design is calm and modern: one font (Inter), six text sizes, three weights, space in steps of 4 px, a warm paper background, one spruce green accent, thin lines instead of boxes, and badges only where they mean something. Light and dark are each designed, not just turned around. `make check` tests the sizes, the weights, the space and the colours against `docs/DESIGN_SYSTEM.md`. Reason: the runner reads on an iPhone, often in a spare minute. Calm pages are easier to read and nicer to come back to.
37. **Five views, not one long page.** One view shows at a time: Today (`top`, `whats-new`), Plan (`plan`), Lessons (`guide`), My data (`analysis`) and Race (`race`, `race-week`, `sources`). On an iPhone the tabs sit in a bar at the bottom, in thumb reach. From 720 px they sit in the header. Why these groups: Today holds what to do now and what is new. The plan, the lessons and the data are each big enough for a view of their own. Race holds everything about race day; "About this site" sits at its end, because its main source is the race website, and it keeps Today short. Each view's address is the id of its first section, so old links, shared links and the back button work, and without JavaScript the page is still one long page. A ready lesson opens on its own, as a reading page. The code is `site/assets/js/lib/views.js`. Reason: one long page with eight sections was hard to find your way in, and a strip that scrolls sideways is hard to use with one thumb.

## Checks

38. **The page is tested in a real browser on every check.** `make check` serves `site/` on the computer and opens it in headless Chrome. It uses the page as a runner would, at 390, 320, 820 and 1280 px, in light and dark: every tab, every link, the back button and the theme button. It fails on console errors, sideways scroll, controls under 44 px and charts drawn at the wrong size, and it compares the countdown with `scripts/common.py`. `scripts/browser.py` talks to Chrome over a pipe with the Python standard library, so there is nothing to install: no npm, no Playwright. Chrome is on GitHub's runners and in the cloud sessions. Reason: the other checks read the files but never saw the page, so a script error or a layout that breaks on a phone could reach the site. (Added at 22 weeks to go.)
