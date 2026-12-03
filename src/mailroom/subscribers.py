# Subscribers and dates: reading subscriber files into Subscriber records,
# counting them, and the newsletter's send date.
# Tested by tests/test_mailroom.py and tests/test_signups.py (run with: uv run pytest).

from dataclasses import dataclass
from datetime import date, timedelta
from typing import Literal

from pydantic import BaseModel, ConfigDict, EmailStr, Field, ValidationError

# Positions of the columns in each line, counting from 0. Only row_fields uses
# them; everything after it reads the Subscriber's named fields.
FIRST_NAME_COLUMN: int = 0
LAST_NAME_COLUMN: int = 1
EMAIL_COLUMN: int = 2
GROUP_COLUMN: int = 3
JOINED_ON_COLUMN: int = 4
CONSENT_COLUMN: int = 5
COLUMN_COUNT: int = 6

# What date.weekday() returns for a Monday.
MONDAY: int = 0

Group = Literal["tea-curious", "gift-buyers", "daily-drinkers"]

# New signups are accepted only from this email domain.
ALLOWED_DOMAIN: str = "example.com"


# The schema and the data model in one place: each field's type is its rule,
# and model_validate refuses any row that breaks one.
class Subscriber(BaseModel):
    # frozen: a subscriber read from a file can't be changed by accident later.
    model_config = ConfigDict(frozen=True)

    first_name: str
    last_name: str
    email: EmailStr
    group: Group
    joined_on: date
    # Without consent we may not email them, so an empty value is refused.
    consent: str = Field(min_length=1)


# The header every subscribers file must start with. Any other header means the
# columns can't be trusted, so nothing in the file is read.
EXPECTED_HEADER: str = "first_name,last_name,email,group,joined_on,consent"


# One broken rule in one row: where it is (the file's line number, the header is
# line 1), which field, and what is wrong.
@dataclass(frozen=True)
class Problem:
    line: int
    field: str
    message: str


# One row after the check: the subscriber when every rule passes, otherwise
# None and one Problem per broken rule.
@dataclass(frozen=True)
class RowResult:
    subscriber: Subscriber | None
    problems: list[Problem]


# A whole file after the check. stopped_because is one plain sentence when the
# file can't be read at all (missing, wrong columns); "" when it could be read.
@dataclass(frozen=True)
class SubscriberFile:
    subscribers: list[Subscriber]
    problems: list[Problem]
    stopped_because: str


def row_fields(line: str) -> dict[str, str]:
    # The raw text of one line, named by column, ready for the model to check.
    row: list[str] = line.split(",")
    return {
        "first_name": row[FIRST_NAME_COLUMN],
        "last_name": row[LAST_NAME_COLUMN],
        "email": row[EMAIL_COLUMN],
        "group": row[GROUP_COLUMN],
        "joined_on": row[JOINED_ON_COLUMN],
        "consent": row[CONSENT_COLUMN],
    }


def model_problems(error: ValidationError, line_number: int) -> list[Problem]:
    # One Problem per broken rule, so a row with two problems shows both.
    return [
        Problem(line=line_number, field=str(detail["loc"][0]), message=detail["msg"])
        for detail in error.errors()
    ]


def our_rules_problems(
    subscriber: Subscriber, line_number: int, run_date: date
) -> list[Problem]:
    # The model checks each field's shape; these check what the values mean for
    # us. The date rule needs run_date, which the row doesn't carry, so it can't
    # live in the model.
    problems: list[Problem] = []
    # Compare the whole domain: "@example.com" in email would also let
    # example.com.evil.net through.
    if subscriber.email.split("@")[1] != ALLOWED_DOMAIN:
        problems = problems + [
            Problem(
                line=line_number,
                field="email",
                message="must be an @" + ALLOWED_DOMAIN + " address",
            )
        ]
    # Joining on the run date itself has already happened, so it is allowed.
    if subscriber.joined_on > run_date:
        problems = problems + [
            Problem(line=line_number, field="joined_on", message="after the run date")
        ]
    return problems


def check_row(line: str, line_number: int, run_date: date) -> RowResult:
    # Checked before the columns are read by position: too few would crash
    # row_fields, and too many would silently drop the extra text.
    found: int = len(line.split(","))
    if found != COLUMN_COUNT:
        return RowResult(
            subscriber=None,
            problems=[
                Problem(
                    line=line_number,
                    field="columns",
                    message="expected "
                    + str(COLUMN_COUNT)
                    + " columns, found "
                    + str(found),
                )
            ],
        )
    try:
        subscriber: Subscriber = Subscriber.model_validate(row_fields(line))
    except ValidationError as error:
        # A refused row is a problem to report, not a crash.
        return RowResult(subscriber=None, problems=model_problems(error, line_number))
    # Our rules run only on rows the model accepted, so joined_on is a real date.
    problems: list[Problem] = our_rules_problems(subscriber, line_number, run_date)
    if len(problems) > 0:
        return RowResult(subscriber=None, problems=problems)
    return RowResult(subscriber=subscriber, problems=[])


def read_subscribers(path: str, run_date: date) -> SubscriberFile:
    # A missing file is the user's mistake, not a bug: one plain sentence,
    # no traceback.
    try:
        # utf-8 is stated so the result doesn't depend on the computer's default.
        with open(path, encoding="utf-8") as data_file:
            lines: list[str] = data_file.read().splitlines()
    except FileNotFoundError:
        return SubscriberFile(
            subscribers=[],
            problems=[],
            stopped_because="Can't read " + path + ": no such file.",
        )
    # An empty file has no header at all, which is wrong columns too.
    header: str = ""
    if len(lines) > 0:
        header = lines[0].strip()
    if header != EXPECTED_HEADER:
        return SubscriberFile(
            subscribers=[],
            problems=[],
            stopped_because=path + " has the wrong columns: expected " + EXPECTED_HEADER,
        )
    # Every row is checked, even after a bad one, so all problems come out at once.
    subscribers: list[Subscriber] = []
    problems: list[Problem] = []
    # lines[0] is the header (line 1 of the file), so the first row is line 2.
    line_number: int = 2
    for line in lines[1:]:
        row: RowResult = check_row(line, line_number, run_date)
        if row.subscriber is not None:
            subscribers = subscribers + [row.subscriber]
        problems = problems + row.problems
        line_number += 1
    return SubscriberFile(subscribers=subscribers, problems=problems, stopped_because="")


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
