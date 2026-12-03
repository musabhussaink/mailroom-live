# Tests for importing new signups (uv run mailroom import <file>).
# Expected names are Musab's predictions for data/new-signups.csv.

from mailroom.subscribers import SignupResult, read_signups

results: list[SignupResult] = read_signups("data/new-signups.csv")


def test_import_accepts_the_valid_signups() -> None:
    accepted: list[str] = [result.first_name for result in results if result.accepted]
    assert accepted == ["Maria", "Sara", "Tom", "Ines"]


def test_import_rejects_the_invalid_signups() -> None:
    rejected: list[str] = [
        result.first_name for result in results if not result.accepted
    ]
    assert rejected == ["Omar", "Lena", "Kofi", "Hana"]
