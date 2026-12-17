"""Push finished work to main, safely. Run with `make push`.

Steps, in this order:
1. Stop if there is work that is not committed.
2. Fetch origin/main and rebase onto it.
3. Remove link lines and trailer lines from the new commit messages.
4. Stop if a new commit has a personal email address as its author or committer.
5. Run all checks (make check).
6. Refresh docs/STATUS.md and commit it if it changed.
7. Push to main. Retry up to 4 times if the network fails.
"""

from __future__ import annotations

import os
import re
import subprocess
import sys
import time

from common import ROOT

TRAILER = re.compile(r"^[A-Za-z][A-Za-z0-9-]*: .+$")


def git(*args: str, check: bool = True, stdin: str | None = None) -> str:
    result = subprocess.run(["git", *args], cwd=ROOT, capture_output=True, text=True, input=stdin)
    if check and result.returncode != 0:
        raise SystemExit(f"git {' '.join(args)} failed:\n{result.stderr.strip()}")
    return result.stdout.strip()


def clean_message(message: str) -> str:
    """Drop lines with links, and a last paragraph made only of 'Key: value' trailer lines."""
    lines = [
        line for line in message.strip().splitlines() if "http://" not in line and "https://" not in line
    ]
    paragraphs = "\n".join(lines).strip().split("\n\n")
    if len(paragraphs) > 1 and all(TRAILER.match(line) for line in paragraphs[-1].splitlines()):
        paragraphs = paragraphs[:-1]
    return "\n\n".join(p.strip() for p in paragraphs if p.strip()) + "\n"


def clean_head() -> None:
    message = git("log", "-1", "--format=%B")
    cleaned = clean_message(message)
    if cleaned.strip() != message.strip():
        git("commit", "--amend", "--no-verify", "--allow-empty", "-F", "-", stdin=cleaned)


def retry(*args: str) -> None:
    for attempt in range(5):
        result = subprocess.run(["git", *args], cwd=ROOT, capture_output=True, text=True)
        if result.returncode == 0:
            return
        if attempt == 4:
            raise SystemExit(f"git {' '.join(args)} failed after 5 tries:\n{result.stderr.strip()}")
        wait = 2 ** (attempt + 1)
        print(f"  network problem, trying again in {wait} s")
        time.sleep(wait)


def main() -> int:
    if "--clean-head" in sys.argv:
        clean_head()
        return 0

    print("1. Is all work committed?")
    if git("status", "--porcelain"):
        print("   No. Commit or remove your changes first:\n" + git("status", "--short"))
        return 1

    print("2. Rebase onto origin/main")
    retry("fetch", "origin", "main")
    rebase = subprocess.run(["git", "rebase", "origin/main"], cwd=ROOT, capture_output=True, text=True)
    if rebase.returncode != 0:
        git("rebase", "--abort", check=False)
        print("   The rebase has a conflict. Nothing was changed. Fix it by hand, then run make push again.")
        print(rebase.stdout + rebase.stderr)
        return 1

    print("3. Clean the new commit messages")
    commits = git("rev-list", "--reverse", "origin/main..HEAD").split()
    if any(
        clean_message(git("log", "-1", "--format=%B", c)).strip()
        != git("log", "-1", "--format=%B", c).strip()
        for c in commits
    ):
        env_editor = {"GIT_EDITOR": "true", "GIT_SEQUENCE_EDITOR": "true"}
        subprocess.run(
            ["git", "rebase", "origin/main", "--exec", f"{sys.executable} scripts/push.py --clean-head"],
            cwd=ROOT,
            check=True,
            capture_output=True,
            env={**os.environ, **env_editor},
        )

    print("4. Are the commit emails private?")
    for email in git("log", "--format=%ae%n%ce", "origin/main..HEAD").splitlines():
        if "noreply" not in email:
            print("   A new commit uses a personal email address. Fix it before you push:")
            print("   git config user.email <a noreply address>, then git commit --amend --reset-author")
            return 1

    print("5. Run all checks")
    if subprocess.run(["make", "check"], cwd=ROOT).returncode != 0:
        print("   Checks failed. Nothing was pushed. Fix the problems, commit, and run make push again.")
        return 1

    print("6. Refresh docs/STATUS.md")
    subprocess.run([sys.executable, "scripts/status.py"], cwd=ROOT, check=True)
    if git("status", "--porcelain", "docs/STATUS.md"):
        git("add", "docs/STATUS.md")
        git("commit", "-m", "Refresh status")

    print("7. Push to main")
    retry("push", "origin", "HEAD:main")
    print("Done. The deploy workflow now checks the site again and publishes it.")
    return 0


if __name__ == "__main__":
    sys.exit(main())
