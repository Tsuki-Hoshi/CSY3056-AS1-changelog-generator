import pytest
from src.commit_parser import parse_commit
from src.release_rules import bump_level_for, decide_bump, next_version
from src.version import BumpLevel, Version

def commits(*messages):
    return [parse_commit(m) for m in messages]


# Section 1: One commit (bump_level_for)

def test_feat_is_minor():
    assert bump_level_for(parse_commit("feat: a")) == BumpLevel.MINOR

def test_fix_is_patch():
    assert bump_level_for(parse_commit("fix: a")) == BumpLevel.PATCH

def test_breaking_is_major():
    assert bump_level_for(parse_commit("fix!: a")) == BumpLevel.MAJOR

@pytest.mark.parametrize("text", ["docs: a", "chore: a", "test: a", "ci: a", "refactor: a"])
def test_other_types_cause_no_release(text):
    assert bump_level_for(parse_commit(text)) == BumpLevel.NONE


# Section 2: Next version (next_version, from 1.5.2)

def test_feat_gives_minor_version():
    assert next_version(Version(1, 5, 2), commits("feat: a")) == Version(1, 6, 0)

def test_fix_gives_patch_version():
    assert next_version(Version(1, 5, 2), commits("fix: a")) == Version(1, 5, 3)

def test_breaking_gives_major_version():
    assert next_version(Version(1, 5, 2), commits("feat!: a")) == Version(2, 0, 0)


# Section 3: Several commits

def test_biggest_bump_wins():
    assert next_version(Version(1, 5, 2), commits("fix: a", "feat: b", "docs: c")) == Version(1, 6, 0)

def test_breaking_beats_everything():
    assert next_version(Version(1, 5, 2), commits("feat: a", "fix!: b")) == Version(2, 0, 0)


# Section 4: Nothing to release

def test_docs_only_is_nothing_to_release():
    assert next_version(Version(1, 5, 2), commits("docs: a", "chore: b")) is None

def test_no_commits_is_nothing_to_release():
    assert next_version(Version(1, 5, 2), commits()) == None


# Section 5: Below 1.0.0 and first release (boundaries)

def test_breaking_before_1_0_bumps_minor():
    assert next_version(Version(0, 3, 1), commits("feat!: a")) == Version(0, 4, 0)

def test_fix_before_1_0_bumps_patch():
    assert next_version(Version(0, 3, 1), commits("fix: a")) == Version(0, 3, 2)

def test_breaking_at_1_0_bumps_major():
    assert next_version(Version(1, 0, 0), commits("feat!: a")) == Version(2, 0, 0)

def test_first_release_feat():
    assert next_version(None, commits("feat: a")) == Version(0, 1, 0)

def test_first_release_fix():
    assert next_version(None, commits("fix: a")) == Version(0, 0, 1)

def test_first_release_breaking():
    assert next_version(None, commits("feat!: a")) == Version(0, 1, 0)

def test_decide_bump_below_1_0():
    assert decide_bump(Version(0, 3, 1), commits("feat!: a")) == BumpLevel.MINOR