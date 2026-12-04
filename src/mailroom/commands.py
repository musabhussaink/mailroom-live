# The commands: the mailroom's command line. The only module that prints, reads
# the clock or exits; the other modules just return values.
# Run with: uv run mailroom subscribers

import asyncio
import os
import sys
import time
from datetime import date

import httpx

from mailroom.checks import check_issue
from mailroom.deliver import (
    RETRY_WAITS,
    EmailStatusResult,
    SendResult,
    check_recipient,
    check_server_url,
    get_email,
    send_email,
)
from mailroom.issue import Issue, read_issue
from mailroom.send import PlanResult, SendPlan, fill_text, idempotency_key, plan_send
from mailroom.send_all import send_at_once, send_one_by_one
from mailroom.subscribers import (
    SubscriberFile,
    next_send,
    read_subscribers,
    since_days_report,
    subscriber_report,
)

USAGE: str = (
    "Usage:\n"
    + "  uv run mailroom subscribers [--since-days N] [--run-date YYYY-MM-DD]\n"
    + "  uv run mailroom next-send [--run-date YYYY-MM-DD]\n"
    + "  uv run mailroom check <issue file>\n"
    + "  uv run mailroom import <signups file> [--run-date YYYY-MM-DD]\n"
    + "  uv run mailroom send <issue file> --dry-run [--run-date YYYY-MM-DD]\n"
    + "  uv run mailroom send <issue file> --latency SECONDS [--at-once N]"
    + " [--run-date YYYY-MM-DD]\n"
    + "  uv run mailroom send-one <issue file> --to <address>"
)

SUBSCRIBERS_PATH: str = "data/subscribers.csv"
# outbox/ is kept out of git: a plan is made fresh by each run.
OUTBOX_FOLDER: str = "outbox"
PLAN_PATH: str = "outbox/plan.json"
# The server and its key come from the environment, never from the code. The
# defaults are the practice server's own address and practice key.
DEFAULT_API_URL: str = "http://localhost:4000"
DEFAULT_API_KEY: str = "re_practice"
# send-one goes to someone who may not be a subscriber, so there is no first
# name to fill in: "Hi {{first_name}}," becomes "Hi there,".
SEND_ONE_FIRST_NAME: str = "there"


def option_value(args: list[str], name: str) -> str:
    # The word typed after an option like --run-date. "" means it wasn't typed,
    # so the caller can pick a default.
    if name in args:
        position: int = args.index(name)
        if position + 1 < len(args):
            return args[position + 1]
    return ""


def problem_summary(subscriber_file: SubscriberFile, path: str) -> str:
    return (
        str(len(subscriber_file.subscribers))
        + " good, "
        + str(len(subscriber_file.problems))
        + " problems in "
        + path
    )


def stop_on_problems(subscriber_file: SubscriberFile, path: str) -> None:
    # A file that can't be read is the user's mistake: one plain sentence and
    # exit code 2, never a traceback.
    if subscriber_file.stopped_because != "":
        print(subscriber_file.stopped_because)
        sys.exit(2)
    # Every problem at once, so the whole file can be fixed in one go.
    for problem in subscriber_file.problems:
        print(
            "line " + str(problem.line) + "  " + problem.field + ": " + problem.message
        )
    if len(subscriber_file.problems) > 0:
        print(problem_summary(subscriber_file, path))
        sys.exit(1)


def main() -> None:
    # `uv run mailroom` calls this (see [project.scripts] in pyproject.toml).
    args: list[str] = sys.argv
    command: str = ""
    if len(args) > 1:
        command = args[1]

    # The only place that reads the clock. Everything else gets the run date
    # passed in, so the tests can use fixed dates that never go stale.
    run_date_text: str = option_value(args, "--run-date")
    if run_date_text == "":
        run_date: date = date.today()
    else:
        run_date = date.fromisoformat(run_date_text)

    if command == "subscribers":
        path: str = "data/subscribers.csv"
        subscriber_file: SubscriberFile = read_subscribers(path, run_date)
        stop_on_problems(subscriber_file, path)
        since_days_text: str = option_value(args, "--since-days")
        if since_days_text == "":
            print(subscriber_report(subscriber_file.subscribers))
        else:
            print(
                since_days_report(
                    subscriber_file.subscribers, run_date, int(since_days_text)
                )
            )
    elif command == "next-send":
        print("Next send: " + str(next_send(run_date)))
    elif command == "check" and len(args) > 2:
        problems: list[str] = check_issue(read_issue(args[2]))
        for problem in problems:
            print(problem)
        if len(problems) > 0:
            # A non-zero exit code tells a script or CI that the issue isn't ready.
            sys.exit(1)
        print("OK")
    elif command == "import" and len(args) > 2:
        signups: SubscriberFile = read_subscribers(args[2], run_date)
        stop_on_problems(signups, args[2])
        print(problem_summary(signups, args[2]))
    elif command == "send" and len(args) > 2:
        # A real send needs --latency, so a plain `send` can't go out by accident.
        if "--dry-run" not in args and option_value(args, "--latency") == "":
            print("Use --dry-run to plan, or --latency SECONDS to send the plan.")
            sys.exit(2)
        plan: SendPlan = plan_or_stop(args[2], run_date)
        if "--dry-run" in args:
            os.makedirs(OUTBOX_FOLDER, exist_ok=True)
            with open(PLAN_PATH, "w", encoding="utf-8") as plan_file:
                plan_file.write(plan.model_dump_json(indent=2) + "\n")
            print(
                "Planned "
                + str(len(plan.entries))
                + " emails in "
                + PLAN_PATH
                + " (dry run: nothing sent)"
            )
        else:
            send_plan(plan, option_value(args, "--latency"), option_value(args, "--at-once"))
    elif command == "send-one" and len(args) > 2 and option_value(args, "--to") != "":
        send_one(args[2], option_value(args, "--to"))
    else:
        print(USAGE)


def plan_or_stop(issue_path: str, run_date: date) -> SendPlan:
    recipients: SubscriberFile = read_subscribers(SUBSCRIBERS_PATH, run_date)
    stop_on_problems(recipients, SUBSCRIBERS_PATH)
    result: PlanResult = plan_send(
        read_issue(issue_path), recipients.subscribers, run_date, issue_path
    )
    for problem in result.problems:
        print(problem)
    if result.plan is None:
        sys.exit(1)
    return result.plan


def number_or_stop(text: str, option: str) -> float:
    # A mistyped option is the user's mistake: one sentence and exit 2.
    try:
        value: float = float(text)
    except ValueError:
        print(option + " must be a number, got '" + text + "'")
        sys.exit(2)
    if value < 0:
        print(option + " must be zero or more, got '" + text + "'")
        sys.exit(2)
    return value


def limit_or_stop(text: str) -> int:
    try:
        limit: int = int(text)
    except ValueError:
        print("--at-once must be a whole number, got '" + text + "'")
        sys.exit(2)
    # A limit of 0 would let nothing in, so the run would wait forever.
    if limit < 1:
        print("--at-once must be 1 or more, got '" + text + "'")
        sys.exit(2)
    return limit


def send_plan(plan: SendPlan, latency_text: str, at_once_text: str) -> None:
    url: str = os.environ.get("RESEND_API_URL", DEFAULT_API_URL)
    key: str = os.environ.get("RESEND_API_KEY", DEFAULT_API_KEY)
    # Refused before anything is sent; every send checks again.
    refusal: str = check_server_url(url)
    if refusal != "":
        print(refusal)
        sys.exit(2)
    latency: float = number_or_stop(latency_text, "--latency")
    # The clock is read here, in commands.py, never in send_all.py.
    started: float = time.perf_counter()
    if at_once_text == "":
        how: str = "one by one"
        with httpx.Client() as client:
            results: list[SendResult] = send_one_by_one(
                client, url, key, plan.entries, latency, RETRY_WAITS
            )
    else:
        limit: int = limit_or_stop(at_once_text)
        how = "at most " + str(limit) + " at once"
        results = asyncio.run(send_all_at_once(plan, url, key, latency, limit))
    milliseconds: int = int((time.perf_counter() - started) * 1000)
    sent_count: int = 0
    position: int = 0
    while position < len(results):
        if results[position].problem == "":
            sent_count += 1
        else:
            print(plan.entries[position].to + ": " + results[position].problem)
        position += 1
    print(
        "Sent "
        + str(sent_count)
        + " of "
        + str(len(plan.entries))
        + " emails "
        + how
        + " in "
        + str(milliseconds)
        + " ms"
    )
    if sent_count < len(plan.entries):
        sys.exit(1)


async def send_all_at_once(
    plan: SendPlan, url: str, key: str, latency: float, limit: int
) -> list[SendResult]:
    async with httpx.AsyncClient() as client:
        return await send_at_once(client, url, key, plan.entries, latency, limit, RETRY_WAITS)


def send_one(issue_path: str, to: str) -> None:
    url: str = os.environ.get("RESEND_API_URL", DEFAULT_API_URL)
    key: str = os.environ.get("RESEND_API_KEY", DEFAULT_API_KEY)
    # Refused before anything is read or sent. send_email checks again, so the
    # guards hold even for code that calls it without coming through here.
    for refusal in [check_server_url(url), check_recipient(to)]:
        if refusal != "":
            print(refusal)
            sys.exit(2)
    issue: Issue = read_issue(issue_path)
    problems: list[str] = check_issue(issue)
    for problem in problems:
        print(problem)
    # A passing check means the subject is there; testing for None as well lets
    # Pyright know subject is a str below.
    if len(problems) > 0 or issue.subject is None:
        sys.exit(1)
    with httpx.Client() as client:
        sent: SendResult = send_email(
            client,
            url,
            key,
            to,
            issue.subject,
            fill_text(issue, SEND_ONE_FIRST_NAME),
            idempotency_key(issue_path, to),
            RETRY_WAITS,
        )
        if sent.status_code is not None:
            print("Status code: " + str(sent.status_code))
        if sent.problem != "" or sent.email_id is None:
            print(sent.problem)
            sys.exit(1)
        print("Id: " + sent.email_id)
        email: EmailStatusResult = get_email(client, url, key, sent.email_id)
        if email.problem != "" or email.status is None:
            print(email.problem)
            sys.exit(1)
        print("Status: " + email.status)


if __name__ == "__main__":
    main()
