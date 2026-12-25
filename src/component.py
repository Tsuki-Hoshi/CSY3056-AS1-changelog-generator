from __future__ import annotations

import logging
from dataclasses import dataclass
from datetime import date
from typing import Iterable

from .changelog import render_changelog
from .commit_parser import Commit, InvalidCommitMessage, is_merge_commit, parse_commit
from .release_rules import decide_bump, next_version
from .version import BumpLevel, Version

logger = logging.getLogger(__name__)


@dataclass(frozen=True)
class ReleasePlan:
    current_version: Version | None
    next_version: Version | None
    bump: BumpLevel
    commits: tuple[Commit, ...]
    skipped: tuple[str, ...]  # messages that are not Conventional Commits
    merges_ignored: int
    changelog: str | None

    @property
    def should_release(self) -> bool:
        return self.next_version is not None


def plan_release(
    current_tag: str | None,
    messages: Iterable[str],
    release_date: date,
    strict: bool = False,
) -> ReleasePlan:
    """Plan the next release from the last tag (None if never released) and
    the commit messages since then. In strict mode an invalid message raises
    InvalidCommitMessage instead of being skipped."""
    current = Version.parse(current_tag) if current_tag is not None else None

    commits: list[Commit] = []
    skipped: list[str] = []
    merges_ignored = 0
    for message in messages:
        if isinstance(message, str) and is_merge_commit(message):
            merges_ignored += 1
            continue
        try:
            commits.append(parse_commit(message))
        except InvalidCommitMessage:
            if strict:
                raise
            skipped.append(message)

    bump = decide_bump(current, commits)
    new_version = next_version(current, commits)
    changelog = (
        render_changelog(new_version, commits, release_date) if new_version is not None else None
    )

    logger.info(
        "Scanned %d commit(s): %d parsed, %d skipped as invalid, %d merge(s) ignored; "
        "bump=%s, next version=%s",
        len(commits) + len(skipped) + merges_ignored,
        len(commits),
        len(skipped),
        merges_ignored,
        bump.name,
        new_version if new_version is not None else "none (nothing to release)",
    )

    return ReleasePlan(
        current_version=current,
        next_version=new_version,
        bump=bump,
        commits=tuple(commits),
        skipped=tuple(skipped),
        merges_ignored=merges_ignored,
        changelog=changelog,
    )
