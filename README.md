# Road to Utrecht

A guide for my first marathon: the HiPRO Utrecht Marathon on Sun 23 May 2027.

The site: https://neasl.github.io/UM/

It has a countdown, the race facts, the plan month by month, lessons, and what my training data shows. It grows in short AI work sessions.

## Start a work session

Open a new AI session on this repo and send one line:

| To | Send this line |
|---|---|
| Get the next lessons | Read prompts/coach.md and do what it says. |
| Check new training data | Read prompts/data.md and do what it says. |
| Fix and tidy the code | Read prompts/maintain.md and do what it says. |

You can add a wish on the same line, for example: *Read prompts/coach.md and do what it says. Also make lesson 3 shorter.* Or write it in `docs/BACKLOG.md` under "Requests from me" and the next run takes it.

Each session ends by pushing to `main`. The site updates a few minutes later.

## Share training data

1. Export your data from Fitbit.
2. Make a new folder `personal/raw/YYYY-MM-DD/`, named with the day of the export.
3. Upload only the workout files (`.csv` or `.json`): runs and gym sessions.
4. Do not upload profile files, sleep files, photos, or route and map files (GPX, TCX, FIT).
5. Start a data run.

Details: `docs/DATA_GUIDE.md`.

## Privacy

The repo is public. Anyone can read every file in it, and its history.

- Training numbers are fine: distance, time, pace, heart rate, how a run felt.
- Never upload anything with your name, email, birth date, address, photos or routes.
- `make check` looks for emails, phone numbers, GPS points, postcodes and bank numbers, and stops the push if it finds one.
- The site asks search engines not to list it.

## One time setup

1. Repo settings, Pages: set Source to **GitHub Actions**.
2. Your GitHub settings, Emails: turn on **Keep my email addresses private**, so your email never appears in a commit.

## How the site goes live

Every push to `main` runs the checks. If they pass, the site is published. If a check fails, nothing is published and the last good version stays online.

## Where to look

| What | Where |
|---|---|
| Where we stand | `docs/STATUS.md` |
| Tasks, ideas and questions for you | `docs/BACKLOG.md` |
| What each session did | `docs/SESSION_LOG.md` |
| The rules for the AI | `AGENTS.md` |
