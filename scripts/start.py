"""Start a run. Usage: make start RUN=coach, RUN=data or RUN=maintain

Before that, a scheduled run can ask: make anything-new RUN=data
It gets the newest main and says YES or NO. On NO, the run stops at once and does nothing else.

Steps, in this order:
1. Get the newest main, so you see what the owner added since the last run.
2. Turn on the git hooks: commit-msg cleans every message, pre-push runs make check.
3. Show what changed since the last run: new data, new requests, edited files.
4. Run all checks. Anything broken comes first.
5. Show the next tasks for this run.
"""

from __future__ import annotations

import subprocess
import sys

from common import (
    ROOT,
    RUNS,
    changes_since_last_run,
    git,
    lesson_tasks,
    log_entries,
    owner_requests,
    parse_backlog,
    waiting_files,
    weeks_to_go,
)
from next import show


def sync() -> None:
    if git("status", "--porcelain"):
        print("   Skipped: there are changes that are not committed. Commit or remove them, then run again.")
        return
    for _ in range(3):
        if subprocess.run(["git", "fetch", "--quiet", "origin", "main"], cwd=ROOT).returncode == 0:
            break
    else:
        print("   Could not reach origin. Check the network, then run again.")
        return
    rebase = subprocess.run(["git", "rebase", "--quiet", "origin/main"], cwd=ROOT, capture_output=True)
    if rebase.returncode != 0:
        git("rebase", "--abort")
        print("   Your branch does not fit on origin/main. Nothing was changed. Fix it before you start.")
        return
    print(f"   Up to date with origin/main ({git('log', '-1', '--format=%h %s')}).")


def work_for(run: str) -> list[str]:
    """What this run has to do now. Empty means: nothing, so the run stops at once."""
    weeks = weeks_to_go()
    tasks, _ = parse_backlog()
    open_tasks = [t for t in tasks if not t.done]
    found = [f"request {t.id}: {t.title}" for t in open_tasks if t.lane == "R" and t.fields.get("run") == run]
    found += [f"URGENT {t.id}: {t.title}" for t in open_tasks if t.urgent and t.lane in RUNS[run]]
    if run == "data":
        found += [f"new file: personal/raw/{name}" for name in waiting_files()]
    if run == "coach":
        # Lessons and content tasks that are late, due this week or due next week.
        soon = [t for t in lesson_tasks() + open_tasks if t.lane == "C" and t.due is not None]
        found += [f"{t.id}: {t.title}" for t in soon if t.due >= weeks - 1]
        found += [f"owner wish: {line}" for line in owner_requests()]
    if run == "maintain":
        found.append("a maintain run always has work: look around, fix, and improve the agent system")
    return found


def anything_new(run: str) -> int:
    print("Get the newest main:")
    sync()
    work = work_for(run)
    if not work:
        print(f"\nNO: nothing to do for a {run} run. Stop here: no checks, no commit, no push.")
        return 0
    print(f"\nYES: a {run} run has work. Go on with make start RUN={run}.")
    for line in work[:8]:
        print(f"  - {line}")
    if len(work) > 8:
        print(f"  - and {len(work) - 8} more")
    return 0


def main() -> int:
    run = sys.argv[1] if len(sys.argv) > 1 else ""
    if run not in RUNS:
        print("Say which run: RUN=coach, RUN=data or RUN=maintain")
        return 1
    if "--anything-new" in sys.argv:
        return anything_new(run)

    print("1. Get the newest main")
    sync()

    print("\n2. Turn on the git hooks")
    git("config", "core.hooksPath", ".githooks")
    print("   On: every commit message is cleaned, and git push runs make check first.")

    print("\n3. What changed since the last run")
    entries = log_entries()
    if entries:
        print(f"   Last run: {entries[-1][0]}")
    changes = changes_since_last_run()
    if changes:
        print("   Read these. The owner may have added data, a request or an answer:")
        for line in changes:
            print(f"   {line}")
    else:
        print("   Nothing new since the last run.")

    print("\n4. Run all checks")
    if subprocess.run(["make", "--no-print-directory", "check"], cwd=ROOT).returncode != 0:
        print("\n   Something is broken. Fix it first, before any other task (AGENTS.md, section 2).")

    print("\n5. Your next tasks")
    show(run)
    print("\nEnd every run with: tick tasks, log the run, commit, make push (AGENTS.md, section 6).")
    return 0


if __name__ == "__main__":
    sys.exit(main())
