# Tests for the Issue class: what an issue file holds and personalize().
# Musab decided the cases and their answers.
# Run with: uv run pytest

from mailroom.issue import Issue, read_issue

issue: Issue = read_issue("docs/issue-01.md")


def test_issue_01_has_one_link_to_the_steep_club() -> None:
    assert issue.links == ["https://kettlebird.example/steep-club"]


def test_personalize_puts_the_first_name_where_the_placeholder_was() -> None:
    personalized: str = issue.personalize("Ayesha")
    assert "Hi Ayesha," in personalized
    assert "{{first_name}}" not in personalized


def test_personalize_leaves_the_unsubscribe_placeholder_as_it_is() -> None:
    assert "Unsubscribe: {{unsubscribe_url}}" in issue.personalize("Ayesha")
