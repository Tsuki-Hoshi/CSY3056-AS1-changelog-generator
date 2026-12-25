from __future__ import annotations

from typing import Iterable

from .commit_parser import Commit
from .version import BumpLevel, Version

# Any other type (docs, chore, test, ...) does not cause a release on its own.
RELEASE_TYPES: dict[str, BumpLevel] = {
    "feat": BumpLevel.MINOR,
    "fix": BumpLevel.PATCH,
}

INITIAL_VERSION = Version(0, 0, 0)


def bump_level_for(commit: Commit) -> BumpLevel:
    if commit.breaking:
        return BumpLevel.MAJOR
    return RELEASE_TYPES.get(commit.type, BumpLevel.NONE)


def decide_bump(current: Version | None, commits: Iterable[Commit]) -> BumpLevel:
    level = max((bump_level_for(commit) for commit in commits), default=BumpLevel.NONE)
    base = current if current is not None else INITIAL_VERSION
    # Before 1.0.0 the software is still unstable, so a breaking change bumps
    # MINOR. Reaching 1.0.0 should be a deliberate decision, not one commit.
    if level is BumpLevel.MAJOR and base.major == 0:
        return BumpLevel.MINOR
    return level


def next_version(current: Version | None, commits: Iterable[Commit]) -> Version | None:
    """The next version, or None if nothing needs releasing."""
    level = decide_bump(current, commits)
    if level is BumpLevel.NONE:
        return None
    base = current if current is not None else INITIAL_VERSION
    return base.bump(level)
