from __future__ import annotations

import subprocess
from pathlib import Path


class GitError(RuntimeError):
    """Raised when git cannot be run or a git command fails."""


def _run(repo: str | Path, *args: str) -> subprocess.CompletedProcess[str]:
    try:
        return subprocess.run(
            ["git", "-C", str(repo), *args],
            capture_output=True,
            text=True,
            encoding="utf-8",
            timeout=30,
        )
    except FileNotFoundError as error:
        raise GitError("git is not installed or not on PATH") from error


def _git(repo: str | Path, *args: str) -> str:
    result = _run(repo, *args)
    if result.returncode != 0:
        raise GitError(result.stderr.strip())
    return result.stdout


def latest_tag(repo: str | Path) -> str | None:
    """The nearest tag starting with v or V behind the current commit, or None."""
    _git(repo, "rev-parse", "--is-inside-work-tree")
    # describe walks back through the history from the current commit, so it
    # finds the latest release on this branch without sorting tag names as text.
    result = _run(repo, "describe", "--tags", "--abbrev=0", "--match", "v*", "--match", "V*")
    return result.stdout.strip() if result.returncode == 0 else None


def messages_since(repo: str | Path, tag: str | None) -> list[str]:
    """Full commit messages after ``tag``, or the whole history if tag is None."""
    revisions = f"{tag}..HEAD" if tag else "HEAD"
    # %x00 puts a null character after each message, so multi-line messages
    # can be split apart safely.
    output = _git(repo, "log", "--format=%B%x00", revisions)
    return [message.strip() for message in output.split("\0") if message.strip()]


def tag_exists(repo: str | Path, version: object) -> bool:
    """True if any branch already has a tag for this version."""
    return bool(_git(repo, "tag", "--list", f"v{version}", f"V{version}").strip())