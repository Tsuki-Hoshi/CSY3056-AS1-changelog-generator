import logging
from datetime import date

import pytest
from src.commit_parser import InvalidCommitMessage
from src.component import plan_release
from src.version import BumpLevel, InvalidVersion, Version

DAY = date(2026, 12, 25)


# Section 1: A normal release

def test_plan_feat_release():
    plan = plan_release("v1.5.2", ["feat: add dark mode", "docs: update README"], DAY)
    assert plan.current_version == Version(1, 5, 2)
    assert plan.next_version == Version(1, 6, 0)
    assert plan.bump is BumpLevel.MINOR
    assert plan.should_release

def test_plan_includes_changelog():
    plan = plan_release("v1.5.2", ["feat: add dark mode", "docs: update README"], DAY)
    assert plan.changelog.startswith("## 1.6.0 (2026-12-25)")
    assert "- add dark mode" in plan.changelog


# Section 2: Nothing to release

def test_nothing_to_release():
    plan = plan_release("v1.5.2", ["docs: a", "chore: b"], DAY)
    assert plan.next_version is None
    assert not plan.should_release
    assert plan.changelog is None
    assert plan.bump is BumpLevel.NONE

def test_no_messages():
    plan = plan_release("v1.5.2", [], DAY)
    assert plan.next_version is None


# Section 3: First release

def test_first_release_without_tag():
    plan = plan_release(None, ["feat: a"], DAY)
    assert plan.current_version is None
    assert plan.next_version == Version(0, 1, 0)


# Section 4: Messy history (normal mode)

def test_invalid_messages_are_skipped():
    plan = plan_release("v1.5.2", ["feat: a", "fixed stuff", "WIP"], DAY)
    assert plan.skipped == ("fixed stuff", "WIP")
    assert plan.next_version == Version(1, 6, 0)

def test_merge_commits_are_ignored():
    plan = plan_release("v1.5.2", ["feat: a", "Merge pull request #1 from x/y"], DAY)
    assert plan.merges_ignored == 1
    assert plan.skipped == ()
    assert len(plan.commits) == 1


# Section 5: Errors (failure cases)

def test_strict_mode_rejects_invalid_message():
    with pytest.raises(InvalidCommitMessage): plan_release("v1.5.2", ["feat: a", "fixed stuff"], DAY, strict=True)

def test_invalid_tag_is_rejected():
    with pytest.raises(InvalidVersion): plan_release("v1.2", ["feat: a"], DAY)

def test_strict_mode_still_ignores_merges():
    plan = plan_release("v1.5.2", ["Merge branch 'x'", "feat: a"], DAY, strict=True)
    assert plan.merges_ignored == 1


# Section 6: The log line (one new thing)

def test_logs_a_summary(caplog):
    with caplog.at_level(logging.INFO):
        plan_release("v1.5.2", ["feat: a", "oops", "Merge branch 'x'"], DAY)
    assert "1 parsed, 1 skipped as invalid, 1 merge(s) ignored" in caplog.text