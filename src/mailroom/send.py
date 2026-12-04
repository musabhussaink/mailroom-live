# Planning a send: one email per subscriber, with every placeholder filled in.
# This module only builds the plan; commands.py writes it to outbox/plan.json.
# Tested by tests/test_send.py.

from dataclasses import dataclass
from datetime import date

from pydantic import BaseModel, ConfigDict

from mailroom.checks import check_issue
from mailroom.issue import Issue
from mailroom.subscribers import Subscriber

COMPANY_ADDRESS_PLACEHOLDER: str = "{{company_address}}"
UNSUBSCRIBE_URL_PLACEHOLDER: str = "{{unsubscribe_url}}"
COMPANY_ADDRESS: str = "12 Leaf Lane, Portland, OR 97201"
UNSUBSCRIBE_URL: str = "https://kettlebird.example/unsubscribe"


# One email: who it goes to and exactly what they will read.
class Entry(BaseModel):
    model_config = ConfigDict(frozen=True)

    to: str
    subject: str
    text: str


# The whole plan, as it is written to outbox/plan.json. It is a model, so the
# same class can check the file again when something reads it back.
class SendPlan(BaseModel):
    model_config = ConfigDict(frozen=True)

    run_date: date
    entries: list[Entry]


# The plan when the issue passes every check, otherwise None and the problems.
@dataclass(frozen=True)
class PlanResult:
    plan: SendPlan | None
    problems: list[str]


# Takes a first name rather than a Subscriber, so send-one can fill in an issue
# for a recipient who isn't on the subscriber list.
def fill_text(issue: Issue, first_name: str) -> str:
    return (
        issue.personalize(first_name)
        .replace(COMPANY_ADDRESS_PLACEHOLDER, COMPANY_ADDRESS)
        .replace(UNSUBSCRIBE_URL_PLACEHOLDER, UNSUBSCRIBE_URL)
    )


def fill_placeholders(issue: Issue, subscriber: Subscriber) -> str:
    return fill_text(issue, subscriber.first_name)


def plan_send(issue: Issue, subscribers: list[Subscriber], run_date: date) -> PlanResult:
    # The check runs first: an issue that breaks a rule gets no plan at all.
    problems: list[str] = check_issue(issue)
    # A passing check means the subject is there; testing for None as well lets
    # Pyright know subject is a str below.
    if len(problems) > 0 or issue.subject is None:
        return PlanResult(plan=None, problems=problems)
    entries: list[Entry] = [
        Entry(
            to=subscriber.email,
            subject=issue.subject,
            text=fill_placeholders(issue, subscriber),
        )
        for subscriber in subscribers
    ]
    return PlanResult(plan=SendPlan(run_date=run_date, entries=entries), problems=[])
