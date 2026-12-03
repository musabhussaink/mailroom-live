# Tests for check_subject: the Subject line rule in docs/email-rules.md.
# Musab decided every case and its answer; the problem words are Musab's words.
# Run with: uv run pytest

from mailroom.checks import check_subject
from mailroom.issue import parse_issue


def issue_with_subject(subject_line: str) -> str:
    # The rest of the issue doesn't matter here, so it's the same short text every time.
    return subject_line + "\nPreview: A short preview.\n\nHi {{first_name}},\n"


def test_check_subject_accepts_a_short_subject() -> None:
    issue_text: str = issue_with_subject("Subject: The Steep Club opens Monday")
    assert check_subject(parse_issue(issue_text)) == []


def test_check_subject_accepts_a_subject_of_exactly_50_characters() -> None:
    issue_text: str = issue_with_subject(
        "Subject: Your Steep Club box ships on Monday with new teas."
    )
    assert check_subject(parse_issue(issue_text)) == []


def test_check_subject_says_too_long_at_51_characters() -> None:
    issue_text: str = issue_with_subject(
        "Subject: Your Steep Club box ships on Monday with fresh teas"
    )
    assert check_subject(parse_issue(issue_text)) == ["too long"]


def test_check_subject_says_empty_when_the_subject_is_empty() -> None:
    issue_text: str = issue_with_subject("Subject: ")
    assert check_subject(parse_issue(issue_text)) == ["empty"]


def test_check_subject_says_empty_when_the_subject_is_only_spaces() -> None:
    issue_text: str = issue_with_subject("Subject:     ")
    assert check_subject(parse_issue(issue_text)) == ["empty"]


def test_check_subject_says_missing_when_there_is_no_subject_line() -> None:
    issue_text: str = "Preview: A short preview.\n\nHi {{first_name}},\n"
    assert check_subject(parse_issue(issue_text)) == ["missing"]
