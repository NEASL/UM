# Backlog

All work, in four lanes. `make next RUN=<run>` reads this file and prints the next tasks.

**Task line:** `- [ ] C-001 · title · due: N weeks to go · done when: what is true when it is finished`

- Lanes: R = requests from the owner, C = content (coach run), A = analysis (data run), M = maintenance (maintain run).
- An R task also needs `run: coach`, `run: data` or `run: maintain`. An A task also needs `data: <which files>`.
- Put `URGENT` right after the title's id for health or safety: `- [ ] A-007 · URGENT · title · ...`
- When a task is finished: `- [x] C-001 · title · done: 21 weeks to go`. Keep it in place.
- Ids never change and are never used twice. A new task takes the next free number in its lane.

## Requests from me

Owner: write a wish here in plain words. Agents: turn each plain line into an R task line, then remove the plain line.

## Content

- [ ] C-001 · Lesson 1: Easy and hard running · due: 21 weeks to go · done when: lesson-01 is live, with the talk test and a tick list for the week
- [ ] C-002 · Lesson 2: The long run · due: 20 weeks to go · done when: lesson-02 is live and shows how the long run grows each month, from the plan data
- [ ] C-003 · Lesson 3: Your paces · due: 19 weeks to go · done when: lesson-03 is live with a pace calculator, and a script checks its sums
- [ ] C-004 · Lesson 4: Strength and mobility · due: 18 weeks to go · done when: lesson-04 is live with a short gym routine for knees and hips
- [ ] C-005 · Lesson 5: Faster runs · due: 16 weeks to go · done when: lesson-05 is live with two example harder runs
- [ ] C-006 · Lesson 6: Rest and recovery · due: 15 weeks to go · done when: lesson-06 is live and explains the lighter week every third or fourth week
- [ ] C-007 · Lesson 7: Pain and illness · due: 14 weeks to go · done when: lesson-07 is live with clear stop signs and the advice to see a physio or doctor
- [ ] C-008 · Lesson 8: Food and drink · due: 12 weeks to go · done when: lesson-08 is live with a plan to practise drinks and gels on long runs
- [ ] C-009 · Lesson 9: Your test race · due: 10 weeks to go · done when: lesson-09 is live and shows which test half time fits goal A, B and C
- [ ] C-010 · Lesson 10: Shoes, kit and warm weather · due: 7 weeks to go · done when: lesson-10 is live with a kit tick list
- [ ] C-011 · Lesson 11: Rest before the race · due: 4 weeks to go · done when: lesson-11 is live with the last three weeks laid out
- [ ] C-012 · Lesson 12: Race week and race day · due: 2 weeks to go · done when: lesson-12 is live and the race-week section has its tick list and a pace plan
- [ ] C-013 · Lesson 13: After the race · due: 1 week to go · done when: lesson-13 is live
- [ ] C-014 · Update the start time and the course when the 2027 programme is out · due: 10 weeks to go · done when: race.json start and course are confirmed with a source, or checked again and still marked not confirmed

## Analysis

- [ ] A-001 · First look at your training · due: 21 weeks to go · data: the first export in personal/raw/ · done when: activities.csv is built by a script and the analysis section shows weekly totals and the first findings
- [ ] A-002 · December check: three runs a week and a 12 km long run · due: 20 weeks to go · data: exports up to the end of December · done when: a finding says how December went against the plan
- [ ] A-003 · January check: a 16 km long run · due: 16 weeks to go · data: exports up to the end of January · done when: a finding says how January went against the plan
- [ ] A-004 · February check: a 21 km long run · due: 12 weeks to go · data: exports up to the end of February · done when: a finding says how February went against the plan
- [ ] A-005 · Test half marathon: which goal fits · due: 7 weeks to go · data: the export with the test race · done when: a finding shows the test time next to goals A, B and C, and the owner is asked to pick one
- [ ] A-006 · April check: the 30 to 32 km runs and your race pace · due: 3 weeks to go · data: exports up to the end of April · done when: a finding says how April went and gives a pace for race day

## Maintenance

- [ ] M-001 · Add a browser test that opens the page and fails on errors · due: 18 weeks to go · done when: make check and the deploy open the page at 360 px and 1280 px wide and fail on a console error or sideways scroll
- [ ] M-002 · Add a check for outside links that no longer work · due: 16 weeks to go · done when: a script lists broken outside links and the maintain run can fix them
- [ ] M-003 · Print view for race day · due: 2 weeks to go · done when: the race-week section prints on one page with the pace plan

## Questions for me

- The first commit in this repo shows your personal email as its author. May I replace that one commit with a clean copy and force push `main` once? This rewrites the history of the repo. Asked at 22 weeks to go.

## Ideas

- Make the site work offline, so it opens on race day with no signal.
- A heart rate zone calculator in lesson 3, if the data has heart rate.
- A small "how did it feel" slider after each run, saved in the browser.
