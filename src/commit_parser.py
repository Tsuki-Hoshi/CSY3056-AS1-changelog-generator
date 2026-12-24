from __future__ import annotations

import re
from dataclasses import dataclass

# Conventional Commits header (https://www.conventionalcommits.org/en/v1.0.0/):
# type, optional "(scope)", optional "!", then ": " and a description that
# starts with a visible character, so "feat: " with nothing after it fails.
_HEADER_PATTERN = re.compile(
    r"^(?P<type>[A-Za-z]+)"
    r"(?:\((?P<scope>[^()\s]+)\))?"
    r"(?P<breaking>!)?"
    r": (?P<description>\S.*)$"
)

# The specification requires this footer to be in capitals.
_BREAKING_FOOTER_PATTERN = re.compile(r"^BREAKING[ -]CHANGE: \S", re.MULTILINE)

# Messages Git and GitHub write when merging branches.
_MERGE_PREFIXES = (
    "Merge pull request ",
    "Merge branch ",
    "Merge remote-tracking branch ",
)


class InvalidCommitMessage(ValueError):
    """Raised when a commit message does not follow the Conventional Commits format."""


@dataclass(frozen=True)
class Commit:
    type: str
    description: str
    scope: str | None = None
    breaking: bool = False


def is_merge_commit(message: str) -> bool:
    return message.lstrip().startswith(_MERGE_PREFIXES)


def parse_commit(message: str) -> Commit:
    if not isinstance(message, str):
        raise TypeError(f"commit message must be a string, not {type(message).__name__}")

    lines = message.strip().splitlines()
    if not lines:
        raise InvalidCommitMessage("commit message is empty")

    header = lines[0].strip()
    match = _HEADER_PATTERN.match(header)
    if match is None:
        raise InvalidCommitMessage(f"not a Conventional Commit header: {header!r}")

    body = "\n".join(lines[1:])
    breaking = (
        match.group("breaking") is not None
        or _BREAKING_FOOTER_PATTERN.search(body) is not None
    )

    return Commit(
        type=match.group("type").lower(),
        description=match.group("description").strip(),
        scope=match.group("scope"),
        breaking=breaking,
    )
