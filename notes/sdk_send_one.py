# send-one again, written with the official Resend SDK (resend on pypi.org) instead
# of our own httpx code in deliver.py, to compare the two. Not part of the mailroom
# package: nothing imports this file, and the mailroom command doesn't use it.
# Run: uv run python notes/sdk_send_one.py docs/issue-01.md delivered@resend.dev

import os
import sys

import resend
from resend.exceptions import ResendError

from mailroom.checks import check_issue
from mailroom.deliver import FROM_ADDRESS, check_recipient, check_server_url
from mailroom.issue import Issue, read_issue
from mailroom.send import fill_text

DEFAULT_API_URL: str = "http://localhost:4000"
DEFAULT_API_KEY: str = "re_practice"
SEND_ONE_FIRST_NAME: str = "there"


def main() -> None:
    issue_path: str = sys.argv[1]
    to: str = sys.argv[2]
    url: str = os.environ.get("RESEND_API_URL", DEFAULT_API_URL)
    key: str = os.environ.get("RESEND_API_KEY", DEFAULT_API_KEY)
    # The SDK has no guards of its own, so ours run first.
    for refusal in [check_server_url(url), check_recipient(to)]:
        if refusal != "":
            print(refusal)
            sys.exit(2)
    # The SDK also reads RESEND_API_URL itself, at import, and falls back to the
    # real https://api.resend.com when it is missing. Setting both here means it
    # only ever uses the address our guard just checked.
    resend.api_url = url
    resend.api_key = key
    issue: Issue = read_issue(issue_path)
    problems: list[str] = check_issue(issue)
    for problem in problems:
        print(problem)
    if len(problems) > 0 or issue.subject is None:
        sys.exit(1)
    params: resend.Emails.SendParams = {
        "from": FROM_ADDRESS,
        "to": to,
        "subject": issue.subject,
        "text": fill_text(issue, SEND_ONE_FIRST_NAME),
    }
    # Every failure, from no server at all to a 422, arrives as one ResendError;
    # error.code says which.
    try:
        sent: resend.Emails.SendResponse = resend.Emails.send(params)
    except ResendError as error:
        print("Error " + str(error.code) + " (" + error.error_type + "): " + error.message)
        sys.exit(1)
    print("Id: " + sent["id"])
    try:
        email: resend.Email = resend.Emails.get(sent["id"])
    except ResendError as error:
        print("Error " + str(error.code) + " (" + error.error_type + "): " + error.message)
        sys.exit(1)
    print("Last event: " + email["last_event"])


if __name__ == "__main__":
    main()
