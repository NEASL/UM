"""Print the next tasks for a run, in the order that run takes them.

Usage: make next RUN=coach, RUN=data or RUN=maintain
"""

from __future__ import annotations

import sys

from common import (
    RUNS,
    days_to_race,
    due_text,
    next_tasks,
    owner_requests,
    plan_month,
    waiting_files,
    weeks_to_go,
)

SHOW = 5  # how many tasks to print


def show(run: str) -> int:
    if run not in RUNS:
        print("Say which run: RUN=coach, RUN=data or RUN=maintain")
        return 1
    weeks = weeks_to_go()
    month = plan_month()
    print(f"{days_to_race()} days to go ({weeks} weeks). Plan month: {month['month']}, {month['phase']}.")
    requests = owner_requests()
    if requests:
        print("\nThe owner wrote new requests in docs/BACKLOG.md. Turn each one into an R task first:")
        for line in requests:
            print(f"  - {line}")
    if run == "data":
        waiting = waiting_files()
        print(f"\nNew files in personal/raw/ waiting for a data run: {len(waiting)}")
        for name in waiting:
            print(f"  - personal/raw/{name}")
    tasks = next_tasks(run, weeks)
    if not tasks:
        print(f"\nNo open tasks for a {run} run.")
        return 0
    print(f"\nNext tasks for a {run} run (do the first one first):")
    for task in tasks[:SHOW]:
        flag = "URGENT · " if task.urgent else ""
        print(f"\n  {task.id} · {flag}{task.title}")
        print(f"     {due_text(task, weeks)}")
        if "data" in task.fields:
            print(f"     data: {task.fields['data']}")
        print(f"     done when: {task.fields.get('done when', '?')}")
    if len(tasks) > SHOW:
        print(f"\n  {len(tasks) - SHOW} more: see docs/BACKLOG.md and site/data/syllabus.json")
    return 0


if __name__ == "__main__":
    sys.exit(show(sys.argv[1] if len(sys.argv) > 1 else ""))
