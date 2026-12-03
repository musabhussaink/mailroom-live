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


# One row of a signups file, after the check: who it is and whether it got in.
@dataclass(frozen=True)
class SignupResult:
    first_name: str
    last_name: str
    accepted: bool
    # Why the row was refused; "" when it was accepted.
    reason: str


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


def data_lines(path: str) -> list[str]:
    # "with" closes the file for us as soon as the block ends.
    # utf-8 is stated so the result doesn't depend on the computer's default.
    with open(path, encoding="utf-8") as data_file:
        lines: list[str] = data_file.read().splitlines()
    # lines[0] is the header (column names), not a subscriber, so skip it.
    return lines[1:]


def read_subscribers(path: str) -> list[Subscriber]:
    # Every row goes through the model, so a bad row stops the program here
    # instead of reaching the reports.
    return [Subscriber.model_validate(row_fields(line)) for line in data_lines(path)]


def rejection_reason(error: ValidationError) -> str:
    # One "field: message" part per broken rule, so a row with two problems
    # shows both.
    reason: str = ""
    for detail in error.errors():
        if reason != "":
            reason += "; "
        reason += str(detail["loc"][0]) + ": " + detail["msg"]
    return reason


def our_rules_reason(subscriber: Subscriber, run_date: date) -> str:
    # The model checks each field's shape; these check what the values mean for
    # us. The date rule needs run_date, which the row doesn't carry, so it can't
    # live in the model. "" means both rules pass.
    reason: str = ""
    # Compare the whole domain: "@example.com" in email would also let
    # example.com.evil.net through.
    if subscriber.email.split("@")[1] != ALLOWED_DOMAIN:
        reason = "email: must be an @" + ALLOWED_DOMAIN + " address"
    # Joining on the run date itself has already happened, so it is allowed.
    if subscriber.joined_on > run_date:
        if reason != "":
            reason += "; "
        reason += "joined_on: after the run date"
    return reason


def check_signup(line: str, run_date: date) -> SignupResult:
    fields: dict[str, str] = row_fields(line)
    try:
        subscriber: Subscriber = Subscriber.model_validate(fields)
    except ValidationError as error:
        # A refused row is an answer, not a crash: report it and go on.
        return SignupResult(
            first_name=fields["first_name"],
            last_name=fields["last_name"],
            accepted=False,
            reason=rejection_reason(error),
        )
    # Our rules run only on rows the model accepted, so joined_on is a real date.
    reason: str = our_rules_reason(subscriber, run_date)
    return SignupResult(
        first_name=fields["first_name"],
        last_name=fields["last_name"],
        accepted=reason == "",
        reason=reason,
    )


def read_signups(path: str, run_date: date) -> list[SignupResult]:
    return [check_signup(line, run_date) for line in data_lines(path)]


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
