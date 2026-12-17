# Data guide

How training data comes in, what may be kept, and how the data run works. The repo is public, so privacy comes first.

## What to upload

1. Export your data from Fitbit.
2. Make a new folder `personal/raw/YYYY-MM-DD/`, named with the day of the export.
3. Put in it only files about workouts: runs and gym sessions. Upload them as they came out of Fitbit.
4. Start a data run: *Read prompts/data.md and do what it says.*

| Upload | Do not upload |
|---|---|
| Workout and exercise files (`.csv`, `.json`) | Profile or account files (name, email, birth date, height, weight) |
| Heart rate during workouts | Sleep, weight, food, or health files |
| A short note in a `.txt` or `.md` file: how runs felt, any pain | Route, map or GPS files (`.gpx`, `.tcx`, `.fit`, `.kml`) |
| | Photos, screenshots, zip files |

`make check` blocks route files, images and zip files, and files in `personal/raw/` that are not `.csv`, `.json`, `.txt` or `.md`.

If you are not sure about a file, do not upload it. Share it in the session chat instead and ask.

## What may be public

**Fine:** distance, time, pace, heart rate, steps, height climbed, how a run felt, the day of a run in `personal/`.

**Never:** a name (yours or anyone else's), email, user name, phone number, birth date, address, home, work or school, the place of a run, GPS points or routes, photos, device ids or serial numbers, bank details, medical records.

On the site, even less: weekly totals and findings only. Never a single run with its date or time of day.

## Checks

`make check` scans every text file for emails, phone numbers, GPS coordinates and bank numbers, and the files in `personal/` and `site/data/` for postcodes. It fails if a `.csv` or `.json` in `personal/` has GPS fields such as `latitude` or `longitude`.

The scan cannot catch everything. A name or a street in a note looks like normal text. The data run reads every new file itself.

## The clean table

`personal/activities.csv` has one row per activity. The data run builds it with a script in `scripts/analysis/`. The columns are fixed, in this order:

| Column | What it holds | Example |
|---|---|---|
| `date` | The day of the activity, Amsterdam time, as year, month, day | from the export |
| `type` | `run`, `gym`, `walk` or `other` | `run` |
| `distance_km` | Distance in km, 2 decimals. Empty for gym | `12.04` |
| `duration_s` | Time in seconds | `4520` |
| `avg_pace_s_per_km` | Average pace in seconds per km. Empty for gym | `375` |
| `avg_hr` | Average heart rate, beats per minute | `148` |
| `max_hr` | Highest heart rate, beats per minute | `171` |
| `elevation_gain_m` | Height climbed, in metres | `35` |
| `rpe` | How hard it felt, from 1 (very easy) to 10 (all out), if the runner said | `4` |
| `notes` | A short note about the run: how it felt, any pain. No names, no places | `knee fine` |
| `source` | The file it came from, inside `personal/raw/` | `export folder/file.json` |

Leave a cell empty when the value is not known. Never guess a value.

## The data run, step by step

The full checklist is `prompts/data.md`. In short:

1. **Safety first.** Read the notes. Pain, injury, illness, dizziness or chest problems: an URGENT task, and tell the owner to see a doctor or physio. Never diagnose.
2. **Privacy.** Look at each new file. Remove anything personal before you commit.
3. **Take it in.** Add the activities to `personal/activities.csv` with a script. No duplicates.
4. **Log it.** One row per file in `docs/DATA_LOG.md`.
5. **Analyse.** Compare with the plan month. Compute every number with a script.
6. **Show it.** Weekly totals in `site/data/training.json`, then the charts and findings in the `analysis` section, as `docs/CONTENT_GUIDE.md` describes.

## Paces and times

- Pace = time in seconds divided by distance in km, rounded to whole seconds, shown as `m:ss` per km.
- Weeks to go for an activity = full days from its date to race day, divided by 7, rounded down. `scripts/common.py` has `weeks_to_go()` for this.
- Compare times in UTC inside scripts. See `docs/ISSUES.md`.
