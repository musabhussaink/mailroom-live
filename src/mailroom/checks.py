# The checks: every rule in docs/email-rules.md, run against an issue's text.
# Tested by tests/test_check_subject.py and tests/test_check_issue.py.

# docs/email-rules.md: an issue starts with "Subject: ..." of 50 characters or fewer.
SUBJECT_PREFIX: str = "Subject:"
SUBJECT_MAX_LENGTH: int = 50
# Rule 2: the line after the subject is "Preview: ..." of 90 characters or fewer.
PREVIEW_PREFIX: str = "Preview:"
PREVIEW_MAX_LENGTH: int = 90
# Rule 3: the reader is greeted by name.
FIRST_NAME_PLACEHOLDER: str = "{{first_name}}"
# Rule 4: a link is written [text](http...), so "](http" marks one; this also
# catches http:// links, not only https://.
LINK_MARKER: str = "](http"
# Rule 5: the issue ends with these two footer lines.
FOOTER_REASON_START: str = "You're getting this because"
FOOTER_UNSUBSCRIBE: str = "Unsubscribe: {{unsubscribe_url}}"


def check_subject(issue_text: str) -> list[str]:
    # A list of problems, so a fine subject gives [] and later rules can add more.
    lines: list[str] = issue_text.splitlines()
    # The rules say the issue *starts* with the Subject line, so only line 0 counts.
    if len(lines) == 0 or lines[0][: len(SUBJECT_PREFIX)] != SUBJECT_PREFIX:
        return ["missing"]
    # strip() so a subject of only spaces counts as empty, and the space after
    # "Subject:" isn't counted towards the 50 characters.
    subject: str = lines[0][len(SUBJECT_PREFIX) :].strip()
    if subject == "":
        return ["empty"]
    if len(subject) > SUBJECT_MAX_LENGTH:
        return ["too long"]
    return []


def check_preview(issue_text: str) -> list[str]:
    lines: list[str] = issue_text.splitlines()
    # The rules say the preview comes right after the subject, so only line 1 counts.
    if len(lines) < 2 or lines[1][: len(PREVIEW_PREFIX)] != PREVIEW_PREFIX:
        return ["missing"]
    preview: str = lines[1][len(PREVIEW_PREFIX) :].strip()
    if len(preview) > PREVIEW_MAX_LENGTH:
        return ["too long"]
    return []


def check_greeting(issue_text: str) -> list[str]:
    if FIRST_NAME_PLACEHOLDER not in issue_text:
        return ["no " + FIRST_NAME_PLACEHOLDER]
    return []


def check_link(issue_text: str) -> list[str]:
    # count, not "in": two links on one line must count as two.
    link_count: int = issue_text.count(LINK_MARKER)
    if link_count != 1:
        return [str(link_count) + " found, need exactly 1"]
    return []


def check_footer(issue_text: str) -> list[str]:
    # Blank lines at the end don't count, so "the last two lines" means the last two
    # lines with text on them.
    lines: list[str] = [line.strip() for line in issue_text.splitlines() if line.strip() != ""]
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


def check_issue(issue_text: str) -> list[str]:
    # Each rule's name goes in front of its problems, so one printed line says which
    # rule failed. The order follows docs/email-rules.md.
    return (
        ["Subject: " + problem for problem in check_subject(issue_text)]
        + ["Preview: " + problem for problem in check_preview(issue_text)]
        + ["Greeting: " + problem for problem in check_greeting(issue_text)]
        + ["Link: " + problem for problem in check_link(issue_text)]
        + ["Footer: " + problem for problem in check_footer(issue_text)]
    )
