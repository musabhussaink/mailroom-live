# The mailroom's logic: reading the subscribers file and counting in it.
# Checked by checks.py (run with: uv run python checks.py).
# Run directly for a report: uv run mailroom.py subscribers

import sys

# Positions of the columns in each line, counting from 0:
# first_name,last_name,email,group,joined_on,consent
EMAIL_COLUMN: int = 2
GROUP_COLUMN: int = 3


def read_subscribers(path: str) -> str:
    # "with" closes the file for us as soon as the block ends.
    # utf-8 is stated so the result doesn't depend on the computer's default.
    with open(path, encoding="utf-8") as subscribers_file:
        return subscribers_file.read()


def subscriber_rows(text: str) -> list[list[str]]:
    lines: list[str] = text.splitlines()
    # lines[0] is the header (column names), not a subscriber, so skip it.
    return [line.split(",") for line in lines[1:]]


def count_emails(text: str) -> int:
    rows: list[list[str]] = subscriber_rows(text)
    return len([row for row in rows if row[EMAIL_COLUMN] != ""])


def count_in_group(text: str, group: str) -> int:
    rows: list[list[str]] = subscriber_rows(text)
    return len([row for row in rows if row[GROUP_COLUMN] == group])


def group_counts(text: str) -> dict[str, int]:
    # Groups are found in the file, not listed by hand, so a new group shows up
    # in the report without changing this code.
    counts: dict[str, int] = {}
    for row in subscriber_rows(text):
        group: str = row[GROUP_COLUMN]
        counts[group] = counts.get(group, 0) + 1
    return counts


def subscriber_report(text: str) -> str:
    report: str = "Subscribers: " + str(len(subscriber_rows(text)))
    counts: dict[str, int] = group_counts(text)
    # Alphabetical, so the report comes out in the same order every time.
    for group in sorted(counts):
        report += "\n" + group + ": " + str(counts[group])
    return report


if __name__ == "__main__":
    if len(sys.argv) > 1 and sys.argv[1] == "subscribers":
        print(subscriber_report(read_subscribers("data/subscribers.csv")))
    else:
        print("Usage: uv run mailroom.py subscribers")
