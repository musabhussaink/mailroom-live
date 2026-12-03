# Tests for check_issue: every rule in docs/email-rules.md, checked together.
# Musab decided the cases and the problem words; each problem line starts with
# the rule's name so the check command can print it as it is.
# Run with: uv run pytest

from mailroom.checks import check_issue
from mailroom.issue import parse_issue, read_issue

SUBJECT_LINE: str = "Subject: The Steep Club opens Monday"
PREVIEW_LINE: str = "Preview: Your monthly tea box, chosen by our blenders."
GREETING_LINE: str = "Hi {{first_name}},"
BODY: str = "On Monday, The Steep Club opens."
LINK_LINES: str = "[Join The Steep Club](https://kettlebird.example/steep-club)"
SIGN_OFF: str = "Steep well,\nThe Kettlebird Tea team"
FOOTER: str = (
    "You're getting this because you joined the Kettlebird Tea waitlist.\n"
    + "Kettlebird Tea, {{company_address}} · Unsubscribe: {{unsubscribe_url}}"
)


def make_issue(preview_line: str, greeting_line: str, link_lines: str, footer: str) -> str:
    # Only the parts a test changes are parameters; the rest stays the same every time.
    return (
        SUBJECT_LINE
        + "\n"
        + preview_line
        + "\n\n"
        + greeting_line
        + "\n\n"
        + BODY
        + "\n\n"
        + link_lines
        + "\n\n"
        + SIGN_OFF
        + "\n\n"
        + footer
        + "\n"
    )


def test_check_issue_finds_no_problems_in_issue_01() -> None:
    assert check_issue(read_issue("docs/issue-01.md")) == []


def test_check_issue_says_preview_too_long_at_91_characters() -> None:
    issue_text: str = make_issue(
        "Preview: Your monthly tea box, chosen by our blenders. "
        + "Founding members get the very first box free.",
        GREETING_LINE,
        LINK_LINES,
        FOOTER,
    )
    assert check_issue(parse_issue(issue_text)) == ["Preview: too long"]


def test_check_issue_says_greeting_has_no_first_name() -> None:
    issue_text: str = make_issue(PREVIEW_LINE, "Hi there,", LINK_LINES, FOOTER)
    assert check_issue(parse_issue(issue_text)) == ["Greeting: no {{first_name}}"]


def test_check_issue_says_two_links_found_counting_an_http_link() -> None:
    two_links: str = (
        "[Join The Steep Club](https://kettlebird.example/steep-club)\n\n"
        + "[See the teas](http://kettlebird.example/teas)"
    )
    issue_text: str = make_issue(PREVIEW_LINE, GREETING_LINE, two_links, FOOTER)
    assert check_issue(parse_issue(issue_text)) == ["Link: 2 found, need exactly 1"]


def test_check_issue_says_greeting_and_footer_when_both_are_missing() -> None:
    issue_text: str = make_issue(PREVIEW_LINE, "", LINK_LINES, "")
    assert check_issue(parse_issue(issue_text)) == ["Greeting: no {{first_name}}", "Footer: missing"]
