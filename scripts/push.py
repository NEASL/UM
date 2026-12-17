"""Push finished work to main, safely. Run with `make push`.

Steps, in this order:
1. Stop if there is work that is not committed.
2. Fetch origin/main and rebase onto it.
3. Clean the new commit messages: no session notes, no links, no trailer lines.
4. Stop if a new commit has a personal email address, or a message that is still not clean.
5. Run all checks (make check).
6. Refresh docs/STATUS.md and commit it if it changed.
7. Push to main. Retry up to 4 times if the network fails.
"""

from __future__ import annotations

import os
import subprocess
import sys
import time
from pathlib import Path

from common import ROOT, clean_message, noisy_lines


def git(*args: str, check: bool = True, stdin: str | None = None) -> str:
    result = subprocess.run(["git", *args], cwd=ROOT, capture_output=True, text=True, input=stdin)
    if check and result.returncode != 0:
        raise SystemExit(f"git {' '.join(args)} failed:\n{result.stderr.strip()}")
    return result.stdout.strip()


def clean_head() -> None:
    message = git("log", "-1", "--format=%B")
    cleaned = clean_message(message)
    if cleaned.strip() != message.strip():
        git("commit", "--amend", "--no-verify", "--allow-empty", "-F", "-", stdin=cleaned)


def clean_file(path: str) -> int:
    """Used by .githooks/commit-msg: clean the message before the commit is made."""
    file = Path(path)
    cleaned = clean_message(file.read_text(encoding="utf-8"))
    if not cleaned.strip():
        print("Commit stopped: the message is empty once session notes and links are removed.")
        print("Write what changed and why, in plain words.")
        return 1
    file.write_text(cleaned, encoding="utf-8")
    return 0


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
    if "--clean-file" in sys.argv:
        return clean_file(sys.argv[sys.argv.index("--clean-file") + 1])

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

    print("4. Are the commits private and clean?")
    for commit in git("rev-list", "origin/main..HEAD").split():
        for line in noisy_lines(git("log", "-1", "--format=%B", commit)):
            print(f"   Commit {commit[:7]} still talks about the session or has a link: {line}")
            print("   Fix the message (git commit --amend), then run make push again.")
            return 1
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
