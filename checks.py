# Checks for reading data/subscribers.csv.
# The functions being checked live in mailroom.py.
# Run with: uv run python checks.py  (no output means every check passed)

from mailroom import count_emails, count_in_group, read_subscribers, subscriber_report

subscribers_text: str = read_subscribers("data/subscribers.csv")

# Reading the file gives back one big piece of text.
assert type(subscribers_text) == str

# 24 subscribers, one email each (the header line is not a subscriber).
assert count_emails(subscribers_text) == 24

# 8 of those subscribers are in the daily-drinkers group.
assert count_in_group(subscribers_text, "daily-drinkers") == 8

# The report printed by `uv run mailroom.py subscribers`: the total, then each
# group in alphabetical order.
expected_report: str = (
    "Subscribers: 24\n"
    + "daily-drinkers: 8\n"
    + "gift-buyers: 8\n"
    + "tea-curious: 8"
)
assert subscriber_report(subscribers_text) == expected_report
