import pytest
from src.version import BumpLevel, InvalidVersion, Version


# Section 1: Reading versions(parse)

@pytest.mark.parametrize("text", ["v1.2", "1.2.3.4", "01.2.3", "1.02.3", "1.2.a3", ""])
def test_parse_rejects_malformed_versions(text):
    with pytest.raises(InvalidVersion):
        Version.parse(text)

def test_parse_plain_version():
    assert Version.parse("1.5.2") == Version(1, 5, 2)

def test_parse_with_v_prefix():
    assert Version.parse("v1.5.2") == Version(1, 5, 2)

def test_parse_with_capital_v_prefix():
    assert Version.parse("V1.5.2") == Version(1, 5, 2)

def test_parse_rejects_non_string():
    with pytest.raises(InvalidVersion): Version.parse(1.5)

def test_parse_zero_version():
    assert Version.parse("0.0.0") == Version(0, 0, 0)

def test_parse_ignores_whitespace():
    assert Version.parse("  1.5.2\n") == Version(1, 5, 2)


# Section 2: Creating a version directly

@pytest.mark.parametrize("numbers", [(-1, 0, 0), (0, -1, 0), (0, 0, -1), (True, 0, 0), (1.5, 0, 0)])
def test_version_rejects_invalid_numbers(numbers):
    with pytest.raises(InvalidVersion): Version(*numbers)


# Section 3: Bumping version

def test_patch_bump():
    assert Version(1, 5, 2).bump(BumpLevel.PATCH) == Version(1, 5, 3)

def test_minor_bump_resets_patch():
    assert Version(1, 5, 2).bump(BumpLevel.MINOR) == Version(1, 6, 0)

def test_major_bump_resets_minor_and_patch():
    assert Version(1, 5, 2).bump(BumpLevel.MAJOR) == Version(2, 0, 0)

def test_none_bump_keeps_version():
    assert Version(1, 5, 2).bump(BumpLevel.NONE) == Version(1, 5, 2)

def test_minor_bump_past_nine():
    assert Version(1, 9, 9).bump(BumpLevel.MINOR) == Version(1, 10, 0)


# Section 4: Comparing and printing

def test_versions_compare_as_numbers():
    assert Version(1, 10, 0) > Version(1, 9, 0)

def test_highest_of_several_tags():
    assert max(Version.parse(t) for t in ["v1.9.0", "v1.10.0", "v1.2.0"]) == Version(1, 10, 0)

def test_str_and_tag():
    version = Version(1, 5, 2)
    assert str(Version(1, 5, 2)) == "1.5.2"
    assert version.tag == "v1.5.2"

def test_bump_levels_are_ordered():
    assert max([BumpLevel.PATCH, BumpLevel.MAJOR, BumpLevel.MINOR]) is BumpLevel.MAJOR