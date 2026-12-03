# Checks for reading data/subscribers.csv.
# The functions being checked live in mailroom.py.
# Run with: uv run python checks.py  (no output means every check passed)

from datetime import date

from mailroom import (
    count_emails,
    count_in_group,
    joined_since,
    next_send,
    option_value,
    read_subscribers,
    since_days_report,
    subscriber_report,
)

subscribers_text: str = read_subscribers("data/subscribers.csv")

# Reading the file gives back one big piece of text.
assert type(subscribers_text) == str

# 24 subscribers, one email each (the header line is not a subscriber).
assert count_emails(subscribers_text) == 24

# 8 of those subscribers are in the daily-drinkers group.
assert count_in_group(subscribers_text, "daily-drinkers") == 8

# The report printed by `uv run mailroom.py subscribers`: the total, then each
# group in alphabetical order.
expected_report: str = (
    "Subscribers: 24\n"
    + "daily-drinkers: 8\n"
    + "gift-buyers: 8\n"
    + "tea-curious: 8"
)
assert subscriber_report(subscribers_text) == expected_report

# --- Dates. Every check uses a fixed run date, never today's, so it gives the same
# answer whenever it runs. Expected results are written down in notes/predictions.md.

run_date: date = date.fromisoformat("2026-11-20")

# 7 subscribers joined from 2026-10-21 to 2026-11-20 (30 days back, both ends included).
assert joined_since(subscribers_text, run_date, 30) == 7
assert (
    since_days_report(subscribers_text, run_date, 30)
    == "Joined in the last 30 days (2026-10-21 to 2026-11-20): 7"
)

# The boundaries, each with a one-subscriber file so only that date is tested.
header: str = "first_name,last_name,email,group,joined_on,consent\n"


def one_subscriber(joined_on: str) -> str:
    return header + "Test,Person,test@example.com,tea-curious," + joined_on + ",test"


assert joined_since(one_subscriber("2026-10-21"), run_date, 30) == 1  # first day counts
assert joined_since(one_subscriber("2026-10-20"), run_date, 30) == 0  # one day too early
assert joined_since(one_subscriber("2026-11-20"), run_date, 30) == 1  # the run date counts
assert joined_since(one_subscriber("2026-11-21"), run_date, 30) == 0  # after the run date

# Next send: the first Monday of the next month.
assert next_send(date.fromisoformat("2026-11-20")) == date.fromisoformat("2026-12-07")
# The run date is itself a first Monday: the next send is still a month on.
assert next_send(date.fromisoformat("2026-12-07")) == date.fromisoformat("2027-01-04")
# The next month starts on a Monday, so day 1 is the send day.
assert next_send(date.fromisoformat("2027-01-15")) == date.fromisoformat("2027-02-01")

# Reading options from the command-line words.
words: list[str] = ["mailroom.py", "next-send", "--run-date", "2026-11-20"]
assert option_value(words, "--run-date") == "2026-11-20"
assert option_value(words, "--since-days") == ""  # not typed
assert option_value(["mailroom.py", "next-send", "--run-date"], "--run-date") == ""  # no value
