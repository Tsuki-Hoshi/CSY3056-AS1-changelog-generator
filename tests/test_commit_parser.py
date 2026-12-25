import pytest
from src.commit_parser import Commit, InvalidCommitMessage, is_merge_commit, parse_commit


# Section 1: Normal messages

def test_parse_simple_feature():
    assert parse_commit("feat: add dark mode") == Commit("feat", "add dark mode")

def test_parse_with_scope():
    assert parse_commit("fix(parser): handle empty input") == Commit("fix", "handle empty input", scope="parser")

def test_parse_non_release_type():
    commit = parse_commit("docs: update README")
    assert commit.type == "docs"

def test_only_first_line_is_header():
    commit = parse_commit("feat: add x\n\nmore details here")
    assert commit.description == "add x"


# Section 2: Breaking changes

def test_exclamation_mark_is_breaking():
    commit = parse_commit("feat!: drop old format")
    assert commit.breaking

def test_exclamation_with_scope():
    assert parse_commit("feat(api)!: remove v1") == Commit("feat", "remove v1", scope="api", breaking=True)

@pytest.mark.parametrize("text", ["fix: a\n\nBREAKING CHANGE: b", "fix: a\n\nBREAKING-CHANGE: b"])
def test_breaking_change_footer(text):
    assert parse_commit(text).breaking

def test_lowercase_footer_is_not_breaking():
    commit = parse_commit("fix: a\n\nbreaking change: b")
    assert commit.breaking == False

def test_normal_commit_is_not_breaking():
    commit = parse_commit("feat: add x")
    assert commit.breaking == False


# Section 3: Messy but valid

def test_uppercase_type_is_lowercased():
    commit = parse_commit("FEAT: add x")
    assert commit.type == "feat"

def test_surrounding_whitespace_ignored():
    commit = parse_commit("  docs: readme  \n")
    assert commit.description == "readme"


# Section 4: Invalid messages

@pytest.mark.parametrize("text", ["", "   ", "feat:", "feat: ", "feat:no space", "add stuff", "feat(): x", "feat(a b): x"])
def test_rejects_invalid_messages(text):
    with pytest.raises(InvalidCommitMessage): parse_commit(text)

def test_rejects_non_string():
    with pytest.raises(TypeError): parse_commit(None)


# Section 5: Merge commits

@pytest.mark.parametrize("text", ["Merge pull request #1 from Tsuki-Hoshi/ci/basic-pipeline", "Merge branch 'main' into feature/release-core"])
def test_detects_merge_commits(text):
    assert is_merge_commit(text)

def test_word_merge_is_not_a_merge_commit():
    assert is_merge_commit("feat: merge two lists") == False