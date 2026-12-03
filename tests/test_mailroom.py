# Tests for mailroom.py, moved from the old checks.py: one test per behavior.
# Run with: uv run pytest

from datetime import date

from mailroom.commands import option_value
from mailroom.subscribers import (
    count_emails,
    count_in_group,
    joined_since,
    next_send,
    read_subscribers,
    since_days_report,
    subscriber_report,
)

# The path is relative to the project folder, so run pytest from there.
subscribers_text: str = read_subscribers("data/subscribers.csv")

# Every date test uses a fixed run date, never today's, so it gives the same answer
# whenever it runs. Expected results are written down in notes/predictions.md.
run_date: date = date.fromisoformat("2026-11-20")

header: str = "first_name,last_name,email,group,joined_on,consent\n"


def one_subscriber(joined_on: str) -> str:
    # A one-subscriber file, so a boundary test checks only that one date.
    return header + "Test,Person,test@example.com,tea-curious," + joined_on + ",test"


# --- Reading and counting subscribers


def test_read_subscribers_returns_one_piece_of_text() -> None:
    assert type(subscribers_text) == str


def test_count_emails_counts_one_per_subscriber_not_the_header() -> None:
    assert count_emails(subscribers_text) == 24


def test_count_in_group_counts_only_that_group() -> None:
    assert count_in_group(subscribers_text, "daily-drinkers") == 8


def test_subscriber_report_shows_total_then_groups_alphabetically() -> None:
    expected_report: str = (
        "Subscribers: 24\n"
        + "daily-drinkers: 8\n"
        + "gift-buyers: 8\n"
        + "tea-curious: 8"
    )
    assert subscriber_report(subscribers_text) == expected_report


# --- Joined in the last N days


def test_joined_since_counts_subscribers_in_the_last_30_days() -> None:
    # 2026-10-21 to 2026-11-20, both ends included.
    assert joined_since(subscribers_text, run_date, 30) == 7


def test_joined_since_with_the_run_date_as_text() -> None:
    # The run date arrives as text, so it is turned into a date before the call:
    # joined_since takes a date, and the type hint is the contract.
    assert joined_since(subscribers_text, date.fromisoformat("2026-11-20"), 30) == 7


def test_since_days_report_shows_the_date_range_and_count() -> None:
    assert (
        since_days_report(subscribers_text, run_date, 30)
        == "Joined in the last 30 days (2026-10-21 to 2026-11-20): 7"
    )


def test_joined_since_counts_the_first_day_of_the_range() -> None:
    assert joined_since(one_subscriber("2026-10-21"), run_date, 30) == 1


def test_joined_since_leaves_out_the_day_before_the_range() -> None:
    assert joined_since(one_subscriber("2026-10-20"), run_date, 30) == 0


def test_joined_since_counts_the_run_date() -> None:
    assert joined_since(one_subscriber("2026-11-20"), run_date, 30) == 1


def test_joined_since_leaves_out_dates_after_the_run_date() -> None:
    assert joined_since(one_subscriber("2026-11-21"), run_date, 30) == 0


# --- Next send: the first Monday of the next month


def test_next_send_is_the_first_monday_of_next_month() -> None:
    assert next_send(date.fromisoformat("2026-11-20")) == date.fromisoformat("2026-12-07")


def test_next_send_on_a_first_monday_is_still_a_month_later() -> None:
    assert next_send(date.fromisoformat("2026-12-07")) == date.fromisoformat("2027-01-04")


def test_next_send_is_day_one_when_next_month_starts_on_a_monday() -> None:
    assert next_send(date.fromisoformat("2027-01-15")) == date.fromisoformat("2027-02-01")


# --- Reading options from the command-line words


def test_option_value_returns_the_word_after_the_option() -> None:
    words: list[str] = ["mailroom.py", "next-send", "--run-date", "2026-11-20"]
    assert option_value(words, "--run-date") == "2026-11-20"


def test_option_value_is_empty_when_the_option_is_not_typed() -> None:
    words: list[str] = ["mailroom.py", "next-send", "--run-date", "2026-11-20"]
    assert option_value(words, "--since-days") == ""


def test_option_value_is_empty_when_the_option_has_no_value() -> None:
    assert option_value(["mailroom.py", "next-send", "--run-date"], "--run-date") == ""
