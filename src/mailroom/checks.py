# The checks: every rule in docs/email-rules.md, run against an Issue.
# Tested by tests/test_check_subject.py and tests/test_check_issue.py.

from mailroom.issue import FIRST_NAME_PLACEHOLDER, Issue

# docs/email-rules.md: an issue starts with "Subject: ..." of 50 characters or fewer.
SUBJECT_MAX_LENGTH: int = 50
# Rule 2: the line after the subject is "Preview: ..." of 90 characters or fewer.
PREVIEW_MAX_LENGTH: int = 90
# Rule 5: the issue ends with these two footer lines.
FOOTER_REASON_START: str = "You're getting this because"
FOOTER_UNSUBSCRIBE: str = "Unsubscribe: {{unsubscribe_url}}"


def check_subject(issue: Issue) -> list[str]:
    # A list of problems, so a fine subject gives [] and later rules can add more.
    if issue.subject is None:
        return ["missing"]
    # A subject of only spaces was already stripped to "", so it counts as empty.
    if issue.subject == "":
        return ["empty"]
    if len(issue.subject) > SUBJECT_MAX_LENGTH:
        return ["too long"]
    return []


def check_preview(issue: Issue) -> list[str]:
    if issue.preview is None:
        return ["missing"]
    if len(issue.preview) > PREVIEW_MAX_LENGTH:
        return ["too long"]
    return []


def check_greeting(issue: Issue) -> list[str]:
    if FIRST_NAME_PLACEHOLDER not in issue.body:
        return ["no " + FIRST_NAME_PLACEHOLDER]
    return []


def check_link(issue: Issue) -> list[str]:
    if len(issue.links) != 1:
        return [str(len(issue.links)) + " found, need exactly 1"]
    return []


def check_footer(issue: Issue) -> list[str]:
    # Blank lines at the end don't count, so "the last two lines" means the last two
    # lines with text on them.
    lines: list[str] = [line.strip() for line in issue.body.splitlines() if line.strip() != ""]
    if len(lines) < 2:
        return ["missing"]
    reason_line: str = lines[len(lines) - 2]
    unsubscribe_line: str = lines[len(lines) - 1]
    if (
        reason_line[: len(FOOTER_REASON_START)] != FOOTER_REASON_START
        or FOOTER_UNSUBSCRIBE not in unsubscribe_line
    ):
        return ["missing"]
    return []


def check_issue(issue: Issue) -> list[str]:
    # Each rule's name goes in front of its problems, so one printed line says which
    # rule failed. The order follows docs/email-rules.md.
    return (
        ["Subject: " + problem for problem in check_subject(issue)]
        + ["Preview: " + problem for problem in check_preview(issue)]
        + ["Greeting: " + problem for problem in check_greeting(issue)]
        + ["Link: " + problem for problem in check_link(issue)]
        + ["Footer: " + problem for problem in check_footer(issue)]
    )
