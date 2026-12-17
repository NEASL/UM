# Personal data

The runner's training data. **This folder is public**, like the rest of the repo. Read `docs/DATA_GUIDE.md` before you add anything.

- `raw/YYYY-MM-DD/` holds each export exactly as it was uploaded, named with the day of the export. Workout files only.
- `activities.csv` is one clean table built from the exports by a script in `scripts/analysis/`.

Never put here: names, emails, birth dates, addresses, photos, device ids, routes or GPS data.

The site never reads this folder. It shows only weekly totals from `site/data/training.json`.
