# The issue: reading a newsletter issue file (e.g. docs/issue-01.md).


def read_issue(path: str) -> str:
    with open(path, encoding="utf-8") as issue_file:
        return issue_file.read()
