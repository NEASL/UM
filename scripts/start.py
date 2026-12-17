"""Start a run. Usage: make start RUN=coach, RUN=data or RUN=maintain

Steps, in this order:
1. Get the newest main, so you see what the owner added since the last run.
2. Turn on the check that runs before every push (.githooks/pre-push).
3. Show what changed since the last run: new data, new requests, edited files.
4. Run all checks. Anything broken comes first.
5. Show the next tasks for this run.
"""

from __future__ import annotations

import subprocess
import sys

from common import ROOT, RUNS, changes_since_last_run, git, log_entries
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


def main() -> int:
    run = sys.argv[1] if len(sys.argv) > 1 else ""
    if run not in RUNS:
        print("Say which run: make start RUN=coach, RUN=data or RUN=maintain")
        return 1

    print("1. Get the newest main")
    sync()

    print("\n2. Turn on the check before every push")
    git("config", "core.hooksPath", ".githooks")
    print("   On: git push now runs make check first.")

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
