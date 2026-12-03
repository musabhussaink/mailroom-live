# Tests for planning a send (uv run mailroom send <issue> --dry-run).
# Musab decided the cases: 24 entries (one per subscriber), the first one to
# Ayesha greeting her by name, nothing left unfilled, and an issue that fails
# the check gives no plan.
# Run with: uv run pytest

from datetime import date

from mailroom.issue import Issue, parse_issue, read_issue
from mailroom.send import PlanResult, plan_send
from mailroom.subscribers import SubscriberFile, read_subscribers

RUN_DATE: date = date(2026, 12, 7)

subscriber_file: SubscriberFile = read_subscribers("data/subscribers.csv", RUN_DATE)
result: PlanResult = plan_send(
    read_issue("docs/issue-01.md"), subscriber_file.subscribers, RUN_DATE
)


def test_plan_has_one_entry_per_subscriber() -> None:
    assert result.plan is not None
    assert len(result.plan.entries) == 24


def test_first_entry_goes_to_ayesha() -> None:
    assert result.plan is not None
    assert result.plan.entries[0].to == "ayesha.khan@example.com"


def test_first_entry_greets_ayesha_by_name() -> None:
    assert result.plan is not None
    assert "Hi Ayesha" in result.plan.entries[0].text


def test_no_entry_has_a_placeholder_left_unfilled() -> None:
    assert result.plan is not None
    unfilled: list[str] = [
        entry.to for entry in result.plan.entries if "{{" in entry.text
    ]
    assert unfilled == []


def test_issue_that_fails_the_check_gives_no_plan() -> None:
    # No greeting line, so check_issue reports "Greeting: no {{first_name}}".
    bad_issue: Issue = parse_issue(
        "Subject: The Steep Club opens Monday\n"
        + "Preview: Your monthly tea box.\n"
        + "\n"
        + "[Join The Steep Club](https://kettlebird.example/steep-club)\n"
        + "\n"
        + "You're getting this because you joined the Kettlebird Tea waitlist.\n"
        + "Kettlebird Tea, {{company_address}} · Unsubscribe: {{unsubscribe_url}}\n"
    )
    bad_result: PlanResult = plan_send(bad_issue, subscriber_file.subscribers, RUN_DATE)
    assert bad_result.plan is None
