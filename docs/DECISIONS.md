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
14. **Interaction stays in the browser.** Tick boxes, done or not done, calculators. Saved in this browser only. No export, import, uploads or accounts. Reason: GitHub Pages is a static host, and nothing personal leaves the device.
15. **Design B, "Calm Coach".** Calm colours, one readable font, big numbers, cards. Light and dark themes. Made more modern and easier to read than the first draft. See `docs/DESIGN_SYSTEM.md`.
16. **One font: Atkinson Hyperlegible Next**, self hosted. Reason: it was made to be easy to read, it has clear figures for numbers, and it is free (SIL Open Font License).
17. **Eight fixed sections.** Their ids never change, because links point to them.

## The plan

18. **The long run grows each month: 12, 16, 21, 28, 32 km, then less in May.** The owner's first idea was 10, 20 and 30 km in January, February and March. The coach made the steps smaller and added December, a test half marathon at the end of March, a peak in April and a lighter May. Reason: a first marathon needs slow, safe growth.
19. **Three runs a week** (easy, harder, long) and 1 or 2 gym sessions. Every third or fourth week is lighter.
20. **Goals: A 3:30 (stretch), B 3:59, C under 4:30.** The test half marathon in March decides which goal to race for.

## Writing

21. **Plain English for a non native reader.** Short sentences, no jargon, no long or middle dashes. A list of banned words lives in `scripts/validate.py`. Running words are explained the first time.

## The repo history

22. **The first commit stays as it is.** It shows the owner's personal email as its author. The owner chose not to rewrite the history (22 weeks to go). Every later commit uses a noreply address, and `make push` stops any commit that does not.
