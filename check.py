# Checks for reading data/subscribers.csv.
# The functions being checked live in mailroom.py.
# Run with: uv run python check.py  (no output means every check passed)

from mailroom import count_emails, count_in_group, read_subscribers

subscribers_text: str = read_subscribers("data/subscribers.csv")

# Reading the file gives back one big piece of text.
assert type(subscribers_text) == str

# 24 subscribers, one email each (the header line is not a subscriber).
assert count_emails(subscribers_text) == 24

# 8 of those subscribers are in the daily-drinkers group.
assert count_in_group(subscribers_text, "daily-drinkers") == 8
