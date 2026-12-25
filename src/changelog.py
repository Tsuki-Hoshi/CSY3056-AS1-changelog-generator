from __future__ import annotations

from datetime import date
from typing import Iterable

from .commit_parser import Commit
from .version import Version


def render_changelog(version: Version, commits: Iterable[Commit], release_date: date) -> str:
    # The date is passed in rather than read from the clock, so the same input
    # always gives the same output, which keeps it testable.
    commits = list(commits)
    sections = [
        ("Breaking changes", [c for c in commits if c.breaking]),
        ("Features", [c for c in commits if not c.breaking and c.type == "feat"]),
        ("Bug fixes", [c for c in commits if not c.breaking and c.type == "fix"]),
    ]

    lines = [f"## {version} ({release_date.isoformat()})"]
    for title, entries in sections:
        if not entries:
            continue
        lines.append("")
        lines.append(f"### {title}")
        lines.extend(f"- {_format_entry(commit)}" for commit in entries)
    return "\n".join(lines) + "\n"


def _format_entry(commit: Commit) -> str:
    if commit.scope:
        return f"{commit.scope}: {commit.description}"
    return commit.description
