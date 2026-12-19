# Backlog

All work, in four lanes. `make start` and `make next` read this file and print the next tasks. The lessons are not listed here: each planned lesson in `site/data/syllabus.json` is a task for the coach run.

**Task line:** `- [ ] C-001 · title · due: N weeks to go · done when: what is true when it is finished`

- Lanes: R = requests from the owner, C = content (coach run), A = analysis (data run), M = maintenance (maintain run).
- An R task also needs `run: coach`, `run: data` or `run: maintain`. An A task also needs `data: <which files>`.
- Put `URGENT` right after the id for health or safety: `- [ ] A-007 · URGENT · title · ...`
- When a task is finished: `- [x] C-001 · title · done: 21 weeks to go`. Keep it in place.
- Ids never change and are never used twice. A new task takes the next free number in its lane.
- Any run may add a task to any lane. Saw something another run should do? Add it in that run's lane (AGENTS.md, section 11).

## Requests from me

> Owner: write a wish here in plain words, one line each. The next run turns it into an R task.

## Content

- [ ] C-001 · Update the start time, the time limit and the course when the 2027 programme is out · due: 10 weeks to go · done when: race.json has the 2027 facts with a source, or they are checked again and still marked not confirmed
- [ ] C-002 · Fill the race-week section: pace plan, race-week list and race morning plan · due: 1 week to go · done when: the race-week section shows them, built from lessons 79 and 82, and a script checks the pace plan

## Analysis

- [ ] A-001 · First look at your training, and build the "My data" charts · due: 21 weeks to go · data: the first export in personal/raw/ · done when: scripts build activities.csv and training.json, and the analysis section shows the tiles, charts and a first finding as in docs/CONTENT_GUIDE.md
- [ ] A-002 · The first two weeks of running: are the easy runs truly easy? · due: 18 weeks to go · data: exports with the first runs of January · done when: a finding gives the runner's easy pace and easy heart rate, ready for the coach to use in lessons
- [ ] A-003 · January check: easy runs and a 12 km long run · due: 16 weeks to go · data: exports up to the end of January · done when: a finding says how January went, and if the easy runs were truly easy
- [ ] A-004 · February check: the first harder runs and an 18 km long run · due: 12 weeks to go · data: exports up to the end of February · done when: a finding says how February went against the plan
- [ ] A-005 · Test half marathon: which goal fits · due: 7 weeks to go · data: the export with the test race · done when: a finding shows the test time next to goals A, B and C, and the owner is asked to pick one
- [ ] A-006 · April check: the 30 to 32 km runs and your race pace · due: 3 weeks to go · data: exports up to the end of April · done when: a finding says how April went and gives a pace for race day

## Maintenance

- [x] M-001 · Add a browser test that opens the page and fails on errors · done: 22 weeks to go
- [ ] M-002 · Test the page in WebKit, the engine of Safari on iPhone · due: 18 weeks to go · done when: the page is checked in WebKit at iPhone size, light and dark, and every problem found is fixed or listed
- [ ] M-003 · Add a check for outside links that no longer work · due: 16 weeks to go · done when: a script lists broken outside links and the maintain run fixes them
- [ ] M-004 · Review the agent system after the first five runs · due: 17 weeks to go · done when: the session log is read, and the prompts, templates and checks are sharpened where runs lost time or made mistakes
- [ ] M-005 · Print view for race day · due: 1 week to go · done when: the race-week section prints on one page with the pace plan
- [ ] M-006 · Keep site/ under 400 KB as the lessons grow · due: 12 weeks to go · done when: the size of a real lesson is measured, the 88 lessons are shown to fit, or a fix is made (for example the Inter file without optical sizes, about 25 KB less) and written in docs/DECISIONS.md

## Questions for me

None right now.

## Ideas

- Make the site work offline, so it opens on race day with no signal.
- A heart rate zone calculator in the lesson on heart rate, if the data has heart rate.
- An icon for the iPhone home screen. It needs one PNG file, which `make check` does not allow yet.
- A soft colour while you tap a row or a tab. On an iPhone a tap shows nothing until the next view opens, because the grey tap flash is turned off. It is a new state in the design, so it needs your yes.
