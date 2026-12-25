from datetime import date

from src.changelog import render_changelog
from src.commit_parser import parse_commit
from src.version import Version

DAY = date(2026, 12, 25)

def commits(*messages):
    return [parse_commit(m) for m in messages]


# Section 1: The whole output

def test_features_and_fixes():
    text = render_changelog(Version(1, 6, 0), commits("feat: add dark mode", "fix: crash on empty save"), DAY)
    expected = (
        "## 1.6.0 (2026-12-25)\n"
        "\n"
        "### Features\n"
        "- add dark mode\n"
        "\n"
        "### Bug fixes\n"
        "- crash on empty save\n"
    )
    assert text == expected

def test_header_has_version_and_date():
    text = render_changelog(Version(1, 6, 0), commits("feat: a"), DAY)
    assert text.splitlines()[0] == "## 1.6.0 (2026-12-25)"


# Section 2: What gets left out

def test_empty_sections_are_left_out():
    text = render_changelog(Version(1, 6, 0), commits("fix: a"), DAY)
    assert "### Features" not in text
    assert "### Breaking changes" not in text

def test_non_release_types_not_listed():
    text = render_changelog(Version(1, 6, 0), commits("feat: a", "docs: update readme", "chore: tidy up"), DAY)
    assert "update readme" not in text
    assert "tidy up" not in text

def test_breaking_change_listed_once():
    text = render_changelog(Version(1, 6, 0), commits("feat(api)!: drop v1"), DAY)
    assert text.count("drop v1") == 1
    assert "### Breaking changes" in text
    assert "### Features" not in text


# Section 3: Formatting

def test_scope_shown_before_description():
    text = render_changelog(Version(1, 6, 0), commits("feat(parser): support scopes"), DAY)
    assert "- parser: support scopes" in text

def test_sections_in_fixed_order():
    text = render_changelog(Version(1, 6, 0), commits("fix: a", "feat: b", "feat!: c"), DAY)
    assert text.index("### Breaking changes") < text.index("### Features") < text.index("### Bug fixes")

def test_ends_with_newline():
    text = render_changelog(Version(1, 6, 0), commits("feat: a"), DAY)
    assert text.endswith("\n")