# The mailroom's logic: reading the subscribers file and counting in it.
# Checked by check.py (run with: uv run python check.py).

# Positions of the columns in each line, counting from 0:
# first_name,last_name,email,group,joined_on,consent
EMAIL_COLUMN: int = 2
GROUP_COLUMN: int = 3


def read_subscribers(path: str) -> str:
    # "with" closes the file for us as soon as the block ends.
    # utf-8 is stated so the result doesn't depend on the computer's default.
    with open(path, encoding="utf-8") as subscribers_file:
        return subscribers_file.read()


def subscriber_rows(text: str) -> list[list[str]]:
    lines: list[str] = text.splitlines()
    # lines[0] is the header (column names), not a subscriber, so skip it.
    return [line.split(",") for line in lines[1:]]


def count_emails(text: str) -> int:
    rows: list[list[str]] = subscriber_rows(text)
    return len([row for row in rows if row[EMAIL_COLUMN] != ""])


def count_in_group(text: str, group: str) -> int:
    rows: list[list[str]] = subscriber_rows(text)
    return len([row for row in rows if row[GROUP_COLUMN] == group])
