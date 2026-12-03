# The mailroom's logic: reading the subscribers file and counting in it.
# Tested by tests/test_mailroom.py (run with: uv run pytest).
# Run directly for a report: uv run mailroom.py subscribers

import sys
from datetime import date, timedelta

# Positions of the columns in each line, counting from 0:
# first_name,last_name,email,group,joined_on,consent
EMAIL_COLUMN: int = 2
GROUP_COLUMN: int = 3
JOINED_ON_COLUMN: int = 4

# What date.weekday() returns for a Monday.
MONDAY: int = 0

# docs/email-rules.md: an issue starts with "Subject: ..." of 50 characters or fewer.
SUBJECT_PREFIX: str = "Subject:"
SUBJECT_MAX_LENGTH: int = 50

USAGE: str = (
    "Usage:\n"
    + "  uv run mailroom.py subscribers [--since-days N] [--run-date YYYY-MM-DD]\n"
    + "  uv run mailroom.py next-send [--run-date YYYY-MM-DD]"
)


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


def option_value(args: list[str], name: str) -> str:
    # The word typed after an option like --run-date. "" means it wasn't typed,
    # so the caller can pick a default.
    if name in args:
        position: int = args.index(name)
        if position + 1 < len(args):
            return args[position + 1]
    return ""


if __name__ == "__main__":
    args: list[str] = sys.argv
    command: str = ""
    if len(args) > 1:
        command = args[1]

    # The only place that reads the clock. Everything above gets the run date
    # passed in, so the tests can use fixed dates that never go stale.
    run_date_text: str = option_value(args, "--run-date")
    if run_date_text == "":
        run_date: date = date.today()
    else:
        run_date = date.fromisoformat(run_date_text)

    if command == "subscribers":
        subscribers_text: str = read_subscribers("data/subscribers.csv")
        since_days_text: str = option_value(args, "--since-days")
        if since_days_text == "":
            print(subscriber_report(subscribers_text))
        else:
            print(since_days_report(subscribers_text, run_date, int(since_days_text)))
    elif command == "next-send":
        print("Next send: " + str(next_send(run_date)))
    else:
        print(USAGE)
