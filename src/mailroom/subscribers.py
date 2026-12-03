# Subscribers and dates: reading the subscribers file into Subscriber records,
# counting them, and the newsletter's send date.
# Tested by tests/test_mailroom.py (run with: uv run pytest).

from dataclasses import dataclass
from datetime import date, timedelta

# Positions of the columns in each line, counting from 0. Only read_subscribers
# uses them; everything after it reads the Subscriber's named fields.
FIRST_NAME_COLUMN: int = 0
LAST_NAME_COLUMN: int = 1
EMAIL_COLUMN: int = 2
GROUP_COLUMN: int = 3
JOINED_ON_COLUMN: int = 4
CONSENT_COLUMN: int = 5

# What date.weekday() returns for a Monday.
MONDAY: int = 0


# frozen: a subscriber read from the file can't be changed by accident later.
@dataclass(frozen=True)
class Subscriber:
    first_name: str
    last_name: str
    email: str
    group: str
    joined_on: date
    consent: str


def read_subscribers(path: str) -> list[Subscriber]:
    # "with" closes the file for us as soon as the block ends.
    # utf-8 is stated so the result doesn't depend on the computer's default.
    with open(path, encoding="utf-8") as subscribers_file:
        lines: list[str] = subscribers_file.read().splitlines()
    # lines[0] is the header (column names), not a subscriber, so skip it.
    rows: list[list[str]] = [line.split(",") for line in lines[1:]]
    return [
        Subscriber(
            first_name=row[FIRST_NAME_COLUMN],
            last_name=row[LAST_NAME_COLUMN],
            email=row[EMAIL_COLUMN],
            group=row[GROUP_COLUMN],
            # Turned into a date once, here, so no one after this sees the text.
            joined_on=date.fromisoformat(row[JOINED_ON_COLUMN]),
            consent=row[CONSENT_COLUMN],
        )
        for row in rows
    ]


def count_emails(subscribers: list[Subscriber]) -> int:
    return len([subscriber for subscriber in subscribers if subscriber.email != ""])


def count_in_group(subscribers: list[Subscriber], group: str) -> int:
    return len([subscriber for subscriber in subscribers if subscriber.group == group])


def group_counts(subscribers: list[Subscriber]) -> dict[str, int]:
    # Groups are found in the file, not listed by hand, so a new group shows up
    # in the report without changing this code.
    counts: dict[str, int] = {}
    for subscriber in subscribers:
        counts[subscriber.group] = counts.get(subscriber.group, 0) + 1
    return counts


def subscriber_report(subscribers: list[Subscriber]) -> str:
    report: str = "Subscribers: " + str(len(subscribers))
    counts: dict[str, int] = group_counts(subscribers)
    # Alphabetical, so the report comes out in the same order every time.
    for group in sorted(counts):
        report += "\n" + group + ": " + str(counts[group])
    return report


def since_start(run_date: date, days: int) -> date:
    return run_date - timedelta(days=days)


def joined_since(subscribers: list[Subscriber], run_date: date, days: int) -> int:
    # Both ends count: joining exactly `days` days ago is "in the last N days".
    # A joined_on after the run date is left out: on that day it hasn't happened yet.
    start: date = since_start(run_date, days)
    return len(
        [
            subscriber
            for subscriber in subscribers
            if start <= subscriber.joined_on <= run_date
        ]
    )


def since_days_report(subscribers: list[Subscriber], run_date: date, days: int) -> str:
    return (
        "Joined in the last "
        + str(days)
        + " days ("
        + str(since_start(run_date, days))
        + " to "
        + str(run_date)
        + "): "
        + str(joined_since(subscribers, run_date, days))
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
