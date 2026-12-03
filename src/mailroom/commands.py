# The commands: the mailroom's command line. The only module that prints, reads
# the clock or exits; the other modules just return values.
# Run with: uv run mailroom subscribers

import os
import sys
from datetime import date

from mailroom.checks import check_issue
from mailroom.issue import read_issue
from mailroom.send import PlanResult, plan_send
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
    + "  uv run mailroom send <issue file> --dry-run [--run-date YYYY-MM-DD]"
)

SUBSCRIBERS_PATH: str = "data/subscribers.csv"
# outbox/ is kept out of git: a plan is made fresh by each run.
OUTBOX_FOLDER: str = "outbox"
PLAN_PATH: str = "outbox/plan.json"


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
        # Nothing can really be sent yet, so a run without --dry-run is refused
        # before anything is read or written.
        if "--dry-run" not in args:
            print("Only --dry-run is supported for now: nothing is sent yet.")
            sys.exit(2)
        recipients: SubscriberFile = read_subscribers(SUBSCRIBERS_PATH, run_date)
        stop_on_problems(recipients, SUBSCRIBERS_PATH)
        result: PlanResult = plan_send(
            read_issue(args[2]), recipients.subscribers, run_date
        )
        for problem in result.problems:
            print(problem)
        if result.plan is None:
            sys.exit(1)
        os.makedirs(OUTBOX_FOLDER, exist_ok=True)
        with open(PLAN_PATH, "w", encoding="utf-8") as plan_file:
            plan_file.write(result.plan.model_dump_json(indent=2) + "\n")
        print(
            "Planned "
            + str(len(result.plan.entries))
            + " emails in "
            + PLAN_PATH
            + " (dry run: nothing sent)"
        )
    else:
        print(USAGE)


if __name__ == "__main__":
    main()
