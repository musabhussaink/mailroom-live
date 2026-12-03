# The issue: reading a newsletter issue file (e.g. docs/issue-01.md) into an Issue.
# This is the only module that takes an issue apart as raw text; everything after
# it works with the Issue object.
# Tested by tests/test_issue.py.

SUBJECT_PREFIX: str = "Subject:"
PREVIEW_PREFIX: str = "Preview:"
FIRST_NAME_PLACEHOLDER: str = "{{first_name}}"
# A link is written [text](http...), so "](" starts the address; checking for "http"
# after it also catches http:// links, not only https://.
LINK_START: str = "]("
LINK_END: str = ")"


class Issue:
    def __init__(
        self, subject: str | None, preview: str | None, body: str, links: list[str]
    ) -> None:
        # None means the line isn't there at all; "" means it's there but empty.
        # The checks tell those apart ("missing" vs "empty").
        self.subject: str | None = subject
        self.preview: str | None = preview
        self.body: str = body
        self.links: list[str] = links

    def personalize(self, first_name: str) -> str:
        # Only {{first_name}} is filled in here; {{unsubscribe_url}} and the rest are
        # left for whoever sends the email.
        return self.body.replace(FIRST_NAME_PLACEHOLDER, first_name)


def header_value(line: str, prefix: str) -> str | None:
    if line[: len(prefix)] != prefix:
        return None
    # strip() so the space after "Subject:" isn't part of the subject.
    return line[len(prefix) :].strip()


def find_links(body: str) -> list[str]:
    links: list[str] = []
    for line in body.splitlines():
        # Every piece after the first starts right after a "](", so two links on one
        # line give two pieces.
        for piece in line.split(LINK_START)[1:]:
            if piece[:4] == "http":
                links = links + [piece.split(LINK_END)[0]]
    return links


def parse_issue(text: str) -> Issue:
    lines: list[str] = text.splitlines()
    # The rules say the subject is line 0 and the preview line 1, so only those count.
    subject: str | None = None
    if len(lines) > 0:
        subject = header_value(lines[0], SUBJECT_PREFIX)
    preview: str | None = None
    if len(lines) > 1:
        preview = header_value(lines[1], PREVIEW_PREFIX)

    # The body is everything after the header lines that were found.
    body_start: int = 0
    if preview is not None:
        body_start = 2
    elif subject is not None:
        body_start = 1
    body: str = ""
    for line in lines[body_start:]:
        body += line + "\n"
    return Issue(subject, preview, body, find_links(body))


def read_issue(path: str) -> Issue:
    with open(path, encoding="utf-8") as issue_file:
        return parse_issue(issue_file.read())
