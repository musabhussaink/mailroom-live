# Predictions: date handling

Written before the code, so a run can prove or disprove them. Each expected result is
also an `assert` in `tests/test_mailroom.py`.

## Decisions

1. **Only the CLI reads today's date.** `date.today()` appears only in the main guard of
   `mailroom.py`, and only when `--run-date` isn't given. Every function that needs
   "today" takes `run_date: date` as a parameter. Why: checks can use fixed dates and
   give the same answer on any day.
2. **"Joined in the last N days" includes both ends.** The window is
   `run_date - N days <= joined_on <= run_date`. Someone who joined exactly N days before
   the run date counts. Someone whose `joined_on` is after the run date doesn't count.
3. **The next send is the first Monday of the next month.** It is always the *next*
   month, even if the run date is itself a first Monday.
4. **Bad input crashes for now.** For example, `--since-days abc` or `--run-date 20-11-2026`
   stops with a `ValueError`, because `try` / `except` isn't taught yet.

## Expected results

| Situation | Expected |
|---|---|
| Run date `2026-11-20`, last 30 days: window | `2026-10-21` to `2026-11-20` |
| Run date `2026-11-20`, last 30 days: count from `data/subscribers.csv` | **7** |
| Joined `2026-10-21` (exactly 30 days back) | counts |
| Joined `2026-10-20` (31 days back) | doesn't count |
| Joined `2026-11-21` (after the run date) | doesn't count |
| Next send, run date `2026-11-20` | **2026-12-07** |
| Next send, run date `2026-12-07` (itself a first Monday) | **2027-01-04** |
| Next send, run date `2027-01-15` (Feb 1 is a Monday) | **2027-02-01** |

## Commands

```bash
uv run python mailroom.py subscribers --since-days 30 --run-date 2026-11-20
# Joined in the last 30 days (2026-10-21 to 2026-11-20): 7

uv run python mailroom.py next-send --run-date 2026-11-20
# Next send: 2026-12-07

uv run python mailroom.py next-send --run-date 2026-12-07
# Next send: 2027-01-04
```

## Verified

- 2026-12-04: a throwaway script run against `data/subscribers.csv` confirmed 7 recent
  subscribers, 2026-10-21 counted, 2026-10-20 not counted, and next sends of 2026-12-07
  and 2027-01-04.
