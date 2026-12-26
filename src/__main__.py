from __future__ import annotations

import argparse
import logging
import sys
from datetime import date

from .commit_parser import InvalidCommitMessage
from .component import plan_release
from .git_reader import GitError, latest_tag, messages_since, tag_exists
from .version import InvalidVersion


def main(argv: list[str] | None = None) -> int:
    parser = argparse.ArgumentParser(
        prog="release-planner",
        description="Work out the next version and release notes from a Git repository.",
    )
    parser.add_argument("--repo", default=".", help="path to the Git repository (default: this folder)")
    parser.add_argument("--notes", action="store_true", help="print the release notes instead of the version")
    parser.add_argument("--strict", action="store_true", help="stop on commit messages that break the format")
    args = parser.parse_args(argv)

    # Logs go to stderr, so stdout holds only the answer for Jenkins to read.
    logging.basicConfig(level=logging.INFO, stream=sys.stderr, format="%(levelname)s %(message)s")

    try:
        tag = latest_tag(args.repo)
        plan = plan_release(tag, messages_since(args.repo, tag), date.today(), strict=args.strict)
        if plan.next_version is not None and tag_exists(args.repo, plan.next_version):
            logging.error("version %s is already taken by another tag", plan.next_version)
            return 1

    except (GitError, InvalidVersion, InvalidCommitMessage) as error:
        logging.error("%s", error)
        return 1

    if args.notes:
        print(plan.changelog if plan.changelog is not None else "Nothing to release")
    else:
        version = plan.next_version or plan.current_version
        print(version if version is not None else "0.0.0")
    return 0


if __name__ == "__main__":
    sys.exit(main())  # pragma: no cover  (only runs as a program, not in tests)
