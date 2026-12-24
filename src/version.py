from __future__ import annotations

import re
from dataclasses import dataclass
from enum import IntEnum

# An optional "v" or "V" (as in Git tags like v1.2.3), then three whole numbers.
# Leading zeros such as "01" are not allowed by Semantic Versioning.
_VERSION_PATTERN = re.compile(r"^[vV]?(0|[1-9]\d*)\.(0|[1-9]\d*)\.(0|[1-9]\d*)$")


class InvalidVersion(ValueError):
    """Raised when text is not a valid MAJOR.MINOR.PATCH version."""


class BumpLevel(IntEnum):
    """How big a version change is. A higher value means a bigger bump, if over several levels are given,
     the highest one that wins."""

    NONE = 0
    PATCH = 1
    MINOR = 2
    MAJOR = 3


@dataclass(frozen=True, order=True)
class Version:
    major: int
    minor: int
    patch: int

    def __post_init__(self) -> None:
        for name in ("major", "minor", "patch"):
            value = getattr(self, name)
            # bool is a subclass of int, so it is rejected explicitly.
            if not isinstance(value, int) or isinstance(value, bool) or value < 0:
                raise InvalidVersion(f"{name} must be a whole number of 0 or more, not {value!r}")

    @classmethod
    def parse(cls, text: str) -> Version:
        """Read a version from text such as ``"1.5.2"`` or ``"v1.5.2"``.

        Raises:
            InvalidVersion: if the text is not exactly three numbers separated
            by dots (``"v1.2"`` and ``"1.2.3.4"`` are both rejected).
        """
        if not isinstance(text, str):
            raise InvalidVersion(f"version must be a string, not {type(text).__name__}")
        match = _VERSION_PATTERN.match(text.strip())
        if match is None:
            raise InvalidVersion(f"not a MAJOR.MINOR.PATCH version: {text!r}")
        major, minor, patch = (int(part) for part in match.groups())
        return cls(major, minor, patch)

    def bump(self, level: BumpLevel) -> Version:
        if level is BumpLevel.MAJOR:
            return Version(self.major + 1, 0, 0)
        if level is BumpLevel.MINOR:
            return Version(self.major, self.minor + 1, 0)
        if level is BumpLevel.PATCH:
            return Version(self.major, self.minor, self.patch + 1)
        return self

    @property
    def tag(self) -> str:
        """The Git tag name for this version, e.g. ``v1.5.2``."""
        return f"v{self}"

    def __str__(self) -> str:
        return f"{self.major}.{self.minor}.{self.patch}"
