import logging
import subprocess

import pytest
from src.__main__ import main
from src.git_reader import GitError, latest_tag, messages_since

def git(repo, *args):
    subprocess.run(
        ["git", "-C", str(repo), "-c", "user.name=Test", "-c", "user.email=test@example.com",
         "-c", "commit.gpgsign=false", *args],
        check=True,
        capture_output=True,
    )

def commit(repo, message):
    git(repo, "commit", "--allow-empty", "-m", message)

@pytest.fixture
def repo(tmp_path):
    git(tmp_path, "init", "-b", "main")
    return tmp_path

def run(repo, capsys, *options):
    code = main(["--repo", str(repo), *options])
    return code, capsys.readouterr().out.strip()


# Section 1: Reading tags (latest_tag)

def test_no_tag_gives_none(repo):
    commit(repo, "feat: a")
    assert latest_tag(repo) is None

def test_finds_latest_tag(repo):
    commit(repo, "feat: a")
    git(repo, "tag", "v0.1.0")
    commit(repo, "feat: b")
    git(repo, "tag", "v0.2.0")
    commit(repo, "feat: c")
    assert latest_tag(repo) == "v0.2.0"

def test_finds_capital_v_tag(repo):
    commit(repo, "feat: a")
    git(repo, "tag", "V1.0.0")
    assert latest_tag(repo) == "V1.0.0"

def test_ignores_other_tags(repo):
    commit(repo, "feat: a")
    git(repo, "tag", "release-1")
    assert latest_tag(repo) is None

def test_not_a_repo_raises(tmp_path):
    with pytest.raises(GitError):
        latest_tag(tmp_path)


# Section 2: Reading messages (messages_since)

def test_messages_since_tag(repo):
    commit(repo, "feat: a")
    git(repo, "tag", "v0.1.0")
    commit(repo, "fix: b")
    commit(repo, "docs: c")
    assert messages_since(repo, "v0.1.0") == ["docs: c", "fix: b"]

def test_messages_without_tag_gives_all(repo):
    commit(repo, "feat: a")
    commit(repo, "fix: b")
    assert messages_since(repo, None) == ["fix: b", "feat: a"]

def test_keeps_multi_line_messages(repo):
    commit(repo, "fix: b\n\nBREAKING CHANGE: c")
    assert messages_since(repo, None) == ["fix: b\n\nBREAKING CHANGE: c"]


# Section 3: The command, normal use

def test_first_release(repo, capsys):
    commit(repo, "feat: a")
    assert run(repo, capsys) == (0, "0.1.0")

def test_patch_after_tag(repo, capsys):
    commit(repo, "feat: a")
    git(repo, "tag", "v0.1.0")
    commit(repo, "fix: b")
    assert run(repo, capsys) == (0, "0.1.1")

def test_breaking_below_1_0(repo, capsys):
    commit(repo, "feat: a")
    git(repo, "tag", "v0.1.0")
    commit(repo, "feat!: b")
    assert run(repo, capsys) == (0, "0.2.0")

def test_nothing_new_prints_current_version(repo, capsys):
    commit(repo, "feat: a")
    git(repo, "tag", "v0.1.0")
    assert run(repo, capsys) == (0, "0.1.0")

def test_nothing_ever_prints_zero(repo, capsys):
    commit(repo, "docs: a")
    assert run(repo, capsys) == (0, "0.0.0")

def test_notes_option(repo, capsys):
    commit(repo, "feat: add dark mode")
    code, output = run(repo, capsys, "--notes")
    assert code == 0
    assert output.startswith("## 0.1.0 (")
    assert "- add dark mode" in output

def test_notes_when_nothing_to_release(repo, capsys):
    commit(repo, "feat: a")
    git(repo, "tag", "v0.1.0")
    assert run(repo, capsys, "--notes") == (0, "Nothing to release")


# Section 4: The command, messy input and failures

def test_invalid_messages_skipped(repo, capsys):
    commit(repo, "fixed stuff")
    commit(repo, "feat: a")
    assert run(repo, capsys) == (0, "0.1.0")

def test_strict_mode_fails(repo, capsys):
    commit(repo, "fixed stuff")
    commit(repo, "feat: a")
    code, output = run(repo, capsys, "--strict")
    assert code == 1

def test_broken_tag_fails(repo, capsys):
    commit(repo, "feat: a")
    git(repo, "tag", "v1.2")
    code, output = run(repo, capsys)
    assert code == 1

def test_not_a_repo_fails(tmp_path, capsys):
    assert run(tmp_path, capsys)[0] == 1

def test_empty_repo_fails(repo, capsys):
    code, output = run(repo, capsys)
    assert code == 1

def test_logs_a_summary(repo, capsys, caplog):
    commit(repo, "feat: a")
    commit(repo, "oops")
    with caplog.at_level(logging.INFO):
        run(repo, capsys)
    assert "1 parsed, 1 skipped as invalid" in caplog.text


# Section 5: Check for Git

def test_missing_git_raises(repo, monkeypatch):
    def no_git(*args, **kwargs):
        raise FileNotFoundError
    monkeypatch.setattr("subprocess.run", no_git)
    with pytest.raises(GitError):
        latest_tag(repo)

# Section 6: Release guard

def test_taken_version_fails(repo, capsys):
    commit(repo, "feat: a")
    git(repo, "tag", "v0.1.0")
    git(repo, "checkout", "-b", "other")
    commit(repo, "feat: b")
    git(repo, "tag", "v0.2.0")
    git(repo, "checkout", "main")
    commit(repo, "feat: c")
    code, output = run(repo, capsys)
    assert code != 0

def test_taken_capital_v_version_fails(repo, capsys):
        commit(repo, "feat: a")
        git(repo, "tag", "v0.1.0")
        git(repo, "checkout", "-b", "other")
        commit(repo, "feat: b")
        git(repo, "tag", "V0.2.0")
        git(repo, "checkout", "main")
        commit(repo, "feat: c")
        code, output = run(repo, capsys)
        assert code != 0