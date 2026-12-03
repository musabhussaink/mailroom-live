# Subscribers and dates: reading the subscribers file, counting in it, and the
# newsletter's send date.
# Tested by tests/test_mailroom.py (run with: uv run pytest).

from datetime import date, timedelta

# Positions of the columns in each line, counting from 0:
# first_name,last_name,email,group,joined_on,consent
EMAIL_COLUMN: int = 2
GROUP_COLUMN: int = 3
JOINED_ON_COLUMN: int = 4

# What date.weekday() returns for a Monday.
MONDAY: int = 0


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


def since_start(run_date: date, days: int) -> date:
    return run_date - timedelta(days=days)


def joined_since(text: str, run_date: date, days: int) -> int:
    # Both ends count: joining exactly `days` days ago is "in the last N days".
    # A joined_on after the run date is left out: on that day it hasn't happened yet.
    start: date = since_start(run_date, days)
    rows: list[list[str]] = subscriber_rows(text)
    return len(
        [
            row
            for row in rows
            if start <= date.fromisoformat(row[JOINED_ON_COLUMN]) <= run_date
        ]
    )


def since_days_report(text: str, run_date: date, days: int) -> str:
    return (
        "Joined in the last "
        + str(days)
        + " days ("
        + str(since_start(run_date, days))
        + " to "
        + str(run_date)
        + "): "
        + str(joined_since(text, run_date, days))
    )


def first_of_next_month(run_date: date) -> date:
    # December has no month 13: the next month is January of the next year.
    if run_date.month == 12:
        return date(run_date.year + 1, 1, 1)
    return date(run_date.year, run_date.month + 1, 1)


def next_send(run_date: date) -> date:
    # Always the first Monday of the *next* month, even when run_date is itself a
    # first Monday: that send is happening today, so the next one is a month on.
    send_date: date = first_of_next_month(run_date)
    while send_date.weekday() != MONDAY:
        send_date += timedelta(days=1)
    return send_date
