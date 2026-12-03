# Tests for importing new signups (uv run mailroom import <file>).
# Expected names, reasons and edge cases are Musab's decisions.

from datetime import date

from mailroom.subscribers import SignupResult, check_signup, read_signups

# A fixed run date, so Tom's 2027-01-15 is always "after the run date" here.
RUN_DATE: date = date(2026, 12, 4)

EMAIL_REASON: str = "email: must be an @example.com address"
DATE_REASON: str = "joined_on: after the run date"

results: list[SignupResult] = read_signups("data/new-signups.csv", RUN_DATE)


def result_for(first_name: str) -> SignupResult:
    return [result for result in results if result.first_name == first_name][0]


def test_import_accepts_the_valid_signups() -> None:
    accepted: list[str] = [result.first_name for result in results if result.accepted]
    assert accepted == ["Maria", "Ines"]


def test_import_rejects_the_invalid_signups() -> None:
    rejected: list[str] = [
        result.first_name for result in results if not result.accepted
    ]
    assert rejected == ["Omar", "Lena", "Kofi", "Hana", "Sara", "Tom"]


def test_import_rejects_an_email_outside_example_com() -> None:
    assert result_for("Sara").reason == EMAIL_REASON


def test_import_rejects_a_join_date_after_the_run_date() -> None:
    assert result_for("Tom").reason == DATE_REASON


def test_signup_joined_on_the_run_date_is_accepted() -> None:
    result: SignupResult = check_signup(
        "Ada,King,ada.king@example.com,tea-curious,2026-12-04,waitlist form", RUN_DATE
    )
    assert result.accepted


def test_signup_with_a_look_alike_domain_is_rejected() -> None:
    result: SignupResult = check_signup(
        "Ada,King,ada.king@notexample.com,tea-curious,2026-11-10,waitlist form",
        RUN_DATE,
    )
    assert result.reason == EMAIL_REASON


def test_signup_with_example_com_inside_another_domain_is_rejected() -> None:
    result: SignupResult = check_signup(
        "Ada,King,ada.king@example.com.evil.net,tea-curious,2026-11-10,waitlist form",
        RUN_DATE,
    )
    assert result.reason == EMAIL_REASON


def test_signup_breaking_both_rules_shows_both_reasons() -> None:
    result: SignupResult = check_signup(
        "Ada,King,ada.king@gmail.com,tea-curious,2027-01-15,waitlist form", RUN_DATE
    )
    assert result.reason == EMAIL_REASON + "; " + DATE_REASON
