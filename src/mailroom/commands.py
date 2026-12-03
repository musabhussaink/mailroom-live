# The commands: the mailroom's command line. The only module that prints, reads
# the clock or exits; the other modules just return values.
# Run with: uv run mailroom subscribers

import sys
from datetime import date

from mailroom.checks import check_issue
from mailroom.issue import read_issue
from mailroom.subscribers import (
    SignupResult,
    Subscriber,
    next_send,
    read_signups,
    read_subscribers,
    since_days_report,
    subscriber_report,
)

USAGE: str = (
    "Usage:\n"
    + "  uv run mailroom subscribers [--since-days N] [--run-date YYYY-MM-DD]\n"
    + "  uv run mailroom next-send [--run-date YYYY-MM-DD]\n"
    + "  uv run mailroom check <issue file>\n"
    + "  uv run mailroom import <signups file> [--run-date YYYY-MM-DD]"
)


def option_value(args: list[str], name: str) -> str:
    # The word typed after an option like --run-date. "" means it wasn't typed,
    # so the caller can pick a default.
    if name in args:
        position: int = args.index(name)
        if position + 1 < len(args):
            return args[position + 1]
    return ""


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
        subscribers: list[Subscriber] = read_subscribers("data/subscribers.csv")
        since_days_text: str = option_value(args, "--since-days")
        if since_days_text == "":
            print(subscriber_report(subscribers))
        else:
            print(since_days_report(subscribers, run_date, int(since_days_text)))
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
        results: list[SignupResult] = read_signups(args[2], run_date)
        for result in results:
            name: str = result.first_name + " " + result.last_name
            if result.accepted:
                print("accepted: " + name)
            else:
                print("rejected: " + name + " (" + result.reason + ")")
    else:
        print(USAGE)


if __name__ == "__main__":
    main()
