"""Shared helpers for the scripts: paths, time, the backlog and the session log.

Only the Python standard library is used here.
"""

from __future__ import annotations

import json
import re
import subprocess
from dataclasses import dataclass, field
from datetime import date, datetime
from pathlib import Path
from zoneinfo import ZoneInfo

ROOT = Path(__file__).resolve().parent.parent
SITE = ROOT / "site"
DOCS = ROOT / "docs"
DATA = SITE / "data"
PERSONAL = ROOT / "personal"
TIME_ZONE = ZoneInfo("Europe/Amsterdam")

# The fixed sections of site/index.html, in order. Never rename or reorder an id.
SECTIONS = ["top", "whats-new", "race", "plan", "analysis", "guide", "race-week", "sources"]

# Which lanes each run takes, in the order it takes them.
RUNS = {
    "coach": ["R", "C"],
    "data": ["R", "A"],
    "maintain": ["R", "M"],
}
LANES = {"R": "Requests from me", "C": "Content", "A": "Analysis", "M": "Maintenance"}


def read_json(path: Path):
    return json.loads(path.read_text(encoding="utf-8"))


def race_fact(fact_id: str) -> dict:
    for fact in read_json(DATA / "race.json")["facts"]:
        if fact["id"] == fact_id:
            return fact
    raise KeyError(fact_id)


def race_date() -> date:
    return date.fromisoformat(race_fact("date")["value"])


def today() -> date:
    """Today's date in Amsterdam."""
    return datetime.now(TIME_ZONE).date()


def days_to_race(on: date | None = None) -> int:
    return (race_date() - (on or today())).days


def weeks_to_go(on: date | None = None) -> int:
    """Full weeks to go. Each week to go runs Monday to Sunday, because the race is on a Sunday."""
    return days_to_race(on) // 7


def plan_month(on: date | None = None) -> dict:
    """The plan month for a date. Before the plan: the first month. After: the last."""
    months = read_json(DATA / "plan.json")["months"]
    names = [datetime(2000, n, 1).strftime("%B") for n in range(1, 13)]
    race = race_date()
    on = on or today()
    match = months[0]
    for entry in months:
        n = names.index(entry["month"]) + 1
        year = race.year - 1 if n > race.month else race.year
        if (year, n) <= (on.year, on.month):
            match = entry
    return match


# Backlog ---------------------------------------------------------------------------------

TASK_LINE = re.compile(r"^- \[( |x)\] ([RCAM])-(\d{3}) · (.+)$")
WEEKS = re.compile(r"^(\d+) weeks? to go$")
TASK_KEYS = {"due", "done when", "run", "data", "done"}


@dataclass
class Task:
    lane: str
    number: int
    done: bool
    title: str
    urgent: bool = False
    fields: dict = field(default_factory=dict)
    line_no: int = 0
    section: str = ""
    label: str = ""  # set for a lesson from the syllabus: its lesson id

    @property
    def id(self) -> str:
        return self.label or f"{self.lane}-{self.number:03d}"

    @property
    def due(self) -> int | None:
        match = WEEKS.match(self.fields.get("due", ""))
        return int(match.group(1)) if match else None


def parse_backlog(path: Path | None = None) -> tuple[list[Task], list[str]]:
    """Return the tasks and a list of format problems."""
    path = path or DOCS / "BACKLOG.md"
    tasks: list[Task] = []
    problems: list[str] = []
    section = ""
    for i, line in enumerate(path.read_text(encoding="utf-8").splitlines(), start=1):
        if line.startswith("## "):
            section = line[3:].strip()
            continue
        if not line.startswith("- ["):
            continue
        match = TASK_LINE.match(line)
        if not match:
            problems.append(f"BACKLOG.md:{i}: task line has the wrong format")
            continue
        done, lane, number, rest = match.groups()
        parts = rest.split(" · ")
        urgent = parts[0] == "URGENT"
        if urgent:
            parts = parts[1:]
        task = Task(lane, int(number), done == "x", parts[0], urgent, line_no=i, section=section)
        for part in parts[1:]:
            key, sep, value = part.partition(": ")
            if not sep or key not in TASK_KEYS:
                problems.append(f"BACKLOG.md:{i}: unknown field '{part}'")
                continue
            task.fields[key] = value
        tasks.append(task)
    return tasks, problems


def weeks_text(n: int) -> str:
    return f"{n} week to go" if n == 1 else f"{n} weeks to go"


LESSON_DONE_WHEN = "it is live, follows the lesson template in docs/CONTENT_GUIDE.md, and make check passes"


def lesson_tasks() -> list[Task]:
    """Each planned lesson in site/data/syllabus.json is a task for the coach run."""
    syllabus = read_json(DATA / "syllabus.json")
    kinds = {k["id"]: k["title"] for k in syllabus["kinds"]}
    tasks = []
    for n, lesson in enumerate(syllabus["lessons"], start=1):
        if lesson["status"] == "live":
            continue
        fields = {
            "due": weeks_text(lesson["due_weeks_to_go"]),
            "done when": LESSON_DONE_WHEN,
        }
        title = f"Lesson {n} · {kinds.get(lesson['kind'], lesson['kind'])} · {lesson['title']}"
        tasks.append(Task("C", 1000 + n, False, title, fields=fields, label=lesson["id"]))
    return tasks


def all_tasks() -> list[Task]:
    """The backlog tasks plus the planned lessons."""
    return parse_backlog()[0] + lesson_tasks()


def next_tasks(run: str, now_weeks: int | None = None) -> list[Task]:
    """Open tasks for a run, in the order the run takes them."""
    tasks = all_tasks()
    now_weeks = weeks_to_go() if now_weeks is None else now_weeks
    picked = []
    for rank, lane in enumerate(RUNS[run]):
        for task in tasks:
            if task.done or task.lane != lane:
                continue
            if lane == "R" and task.fields.get("run") != run:
                continue
            due = task.due if task.due is not None else -1
            picked.append(((not task.urgent, rank, -due, task.number), task))
    return [task for _, task in sorted(picked, key=lambda pair: pair[0])]


def due_text(task: Task, now_weeks: int) -> str:
    if task.due is None:
        return "no due week"
    if task.due > now_weeks:
        return f"LATE by {task.due - now_weeks} week(s)"
    return f"due at {task.due} weeks to go ({now_weeks - task.due} week(s) from now)"


def owner_requests() -> list[str]:
    """Plain lines the owner wrote under "Requests from me" that are not task lines yet."""
    lines, inside = [], False
    for line in (DOCS / "BACKLOG.md").read_text(encoding="utf-8").splitlines():
        if line.startswith("## "):
            inside = line == "## Requests from me"
        elif inside and line.strip() and not line.startswith((">", "- [")):
            lines.append(line.strip())
    return lines


# Session log -----------------------------------------------------------------------------

LOG_HEAD = re.compile(r"^## Run (\d{3}) · (coach|data|maintain) · (\d+) weeks? to go$")


def log_entries(path: Path | None = None) -> list[tuple[str, list[str]]]:
    """Return (heading, lines) for each run in docs/SESSION_LOG.md, oldest first."""
    path = path or DOCS / "SESSION_LOG.md"
    entries: list[tuple[str, list[str]]] = []
    for line in path.read_text(encoding="utf-8").splitlines():
        if line.startswith("## Run "):
            entries.append((line[3:], []))
        elif entries and line.strip():
            entries[-1][1].append(line)
    return entries


# Data log ----------------------------------------------------------------------------------

RAW = PERSONAL / "raw"


def logged_files(path: Path | None = None) -> list[str]:
    """Files listed in docs/DATA_LOG.md, as paths inside personal/raw/, like 'export-folder/file.csv'."""
    path = path or DOCS / "DATA_LOG.md"
    files = []
    for line in path.read_text(encoding="utf-8").splitlines():
        cells = [c.strip().strip("`") for c in line.strip().strip("|").split("|")]
        if line.startswith("|") and cells and "/" in cells[0] and not cells[0].startswith("-"):
            files.append(cells[0])
    return files


def waiting_files() -> list[str]:
    """Files in personal/raw/ that no data run has logged yet."""
    logged = set(logged_files())
    found = [
        p.relative_to(RAW).as_posix() for p in sorted(RAW.rglob("*")) if p.is_file() and p.name != ".gitkeep"
    ]
    return [name for name in found if name not in logged]


# Git -----------------------------------------------------------------------------------


def git(*args: str) -> str:
    """Run git in the repo and return its output, or "" if git fails."""
    try:
        result = subprocess.run(["git", *args], cwd=ROOT, capture_output=True, text=True, check=True)
    except (OSError, subprocess.CalledProcessError):
        return ""
    return result.stdout.strip()


def changes_since_last_run() -> list[str]:
    """Commits after the last run's log entry, with their files. Mostly what the owner added."""
    last = git("log", "-1", "--format=%H", "--", "docs/SESSION_LOG.md")
    if not last:
        return []
    out = git("log", "--reverse", "--format=@@%h %s", "--name-status", f"{last}..HEAD")
    lines, skip = [], False
    for line in out.splitlines():
        if line.startswith("@@"):
            skip = line.endswith(" Refresh status")
            if not skip:
                lines.append(line[2:])
        elif line.strip() and not skip:
            status, _, name = line.partition("\t")
            lines.append(f"    {status} {name}")
    return lines


# Commit messages ---------------------------------------------------------------------------

# A commit message says what changed and why. Nothing about the session, the AI or its tools.
COMMIT_NOISE = re.compile(
    r"https?://|claude\.ai|session_[a-z0-9]|co-authored-by|signed-off-by|generated (with|by)"
    r"|^[a-z-]*session[a-z-]*:|\U0001F916",
    re.I,
)
TRAILER = re.compile(r"^[A-Za-z][A-Za-z0-9-]*: .+$")


def clean_message(message: str) -> str:
    """Drop session notes, links and trailer lines. Keep what changed and why."""
    lines = [line.rstrip() for line in message.strip().splitlines() if not COMMIT_NOISE.search(line)]
    paragraphs = [p.strip() for p in "\n".join(lines).split("\n\n") if p.strip()]
    while len(paragraphs) > 1 and all(TRAILER.match(line) for line in paragraphs[-1].splitlines()):
        paragraphs.pop()
    return "\n\n".join(paragraphs) + "\n" if paragraphs else ""


def noisy_lines(message: str) -> list[str]:
    """Lines of a commit message that talk about the session, the AI or its tools."""
    return [line for line in message.splitlines() if COMMIT_NOISE.search(line)]
