# Tests for reading a subscribers file into good subscribers and problems
# (uv run mailroom import <file>). Expected lines, fields, messages and edge
# cases are Musab's decisions.

from datetime import date

from mailroom.subscribers import RowResult, SubscriberFile, check_row, read_subscribers

# A fixed run date, so Tom's 2027-01-15 is always "after the run date" here.
RUN_DATE: date = date(2026, 12, 4)

EMAIL_MESSAGE: str = "must be an @example.com address"
DATE_MESSAGE: str = "after the run date"

result: SubscriberFile = read_subscribers("data/new-signups.csv", RUN_DATE)


def test_new_signups_gives_the_two_good_subscribers() -> None:
    first_names: list[str] = [
        subscriber.first_name for subscriber in result.subscribers
    ]
    assert first_names == ["Maria", "Ines"]


def test_new_signups_gives_six_problems() -> None:
    assert len(result.problems) == 6


def test_each_problem_names_its_line_and_field() -> None:
    lines_and_fields: list[str] = [
        str(problem.line) + " " + problem.field for problem in result.problems
    ]
    assert lines_and_fields == [
        "3 email",
        "4 consent",
        "5 group",
        "6 joined_on",
        "7 email",
        "8 joined_on",
    ]


def test_an_email_outside_example_com_is_a_problem() -> None:
    assert result.problems[4].message == EMAIL_MESSAGE


def test_a_join_date_after_the_run_date_is_a_problem() -> None:
    assert result.problems[5].message == DATE_MESSAGE


def test_a_file_with_the_right_columns_does_not_stop() -> None:
    assert result.stopped_because == ""


def test_a_missing_file_stops_with_one_plain_sentence() -> None:
    missing: SubscriberFile = read_subscribers("data/no-such-file.csv", RUN_DATE)
    assert missing.stopped_because == "Can't read data/no-such-file.csv: no such file."


def test_wrong_columns_stop_with_one_plain_sentence() -> None:
    wrong: SubscriberFile = read_subscribers("tests/data/wrong-columns.csv", RUN_DATE)
    assert wrong.stopped_because == (
        "tests/data/wrong-columns.csv has the wrong columns: expected "
        + "first_name,last_name,email,group,joined_on,consent"
    )


def test_a_short_row_is_one_columns_problem_on_its_line() -> None:
    short: SubscriberFile = read_subscribers("tests/data/short-row.csv", RUN_DATE)
    found: list[str] = [
        str(problem.line) + " " + problem.field + ": " + problem.message
        for problem in short.problems
    ]
    assert found == ["3 columns: expected 6 columns, found 5"]


def test_a_short_row_does_not_stop_the_other_rows() -> None:
    short: SubscriberFile = read_subscribers("tests/data/short-row.csv", RUN_DATE)
    first_names: list[str] = [subscriber.first_name for subscriber in short.subscribers]
    assert first_names == ["Maria", "Ines"]


def test_a_row_with_seven_columns_is_one_columns_problem() -> None:
    row: RowResult = check_row(
        "Ada,King,ada.king@example.com,tea-curious,2026-11-10,waitlist form,extra",
        2,
        RUN_DATE,
    )
    assert row.subscriber is None
    assert [problem.field + ": " + problem.message for problem in row.problems] == [
        "columns: expected 6 columns, found 7"
    ]


def test_a_row_joined_on_the_run_date_has_no_problems() -> None:
    row: RowResult = check_row(
        "Ada,King,ada.king@example.com,tea-curious,2026-12-04,waitlist form",
        2,
        RUN_DATE,
    )
    assert row.subscriber is not None
    assert row.problems == []


def test_a_look_alike_domain_is_one_email_problem() -> None:
    row: RowResult = check_row(
        "Ada,King,ada.king@notexample.com,tea-curious,2026-11-10,waitlist form",
        2,
        RUN_DATE,
    )
    assert [problem.field for problem in row.problems] == ["email"]


def test_example_com_inside_another_domain_is_one_email_problem() -> None:
    row: RowResult = check_row(
        "Ada,King,ada.king@example.com.evil.net,tea-curious,2026-11-10,waitlist form",
        2,
        RUN_DATE,
    )
    assert [problem.field for problem in row.problems] == ["email"]


def test_a_row_breaking_both_rules_has_both_problems() -> None:
    row: RowResult = check_row(
        "Ada,King,ada.king@gmail.com,tea-curious,2027-01-15,waitlist form",
        2,
        RUN_DATE,
    )
    assert [problem.message for problem in row.problems] == [
        EMAIL_MESSAGE,
        DATE_MESSAGE,
    ]
