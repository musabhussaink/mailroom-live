# AGENTS.md — mailroom-live

Read this whole file before doing anything in this project. It is the single source of
truth for how agents (Claude Code, Codex, etc.) work here.

## 1. What this project is

- **mailroom-live** is a **personal learning project**. Musab is learning programming
  fundamentals by building a small "mailroom" program in Python, step by step.
- Course: Agent Factory — *Programming Fundamentals in the AI Era* (Chapter 13)
  <https://agentfactory.panaversity.org/building-ai-workers/programming-fundamentals/>
- The goal is **understanding**, not output. A small program Musab can explain line by
  line beats a big one Musab can't.
- What the mailroom program will do is decided by Musab, one feature at a time. Nothing
  is built yet beyond a hello-world entry point.

## 2. Learning progress

**Current position: finished Lesson 13.10 (When it breaks: reading an error).**

| Lesson | Title | Status |
|---|---|---|
| 13.1 | You read, the agent writes | done |
| 13.2 | The workbench | done |
| 13.3 | Values, types and variables | done |
| 13.4 | Decisions and repetition | done |
| 13.5 | Two conditions, empty values and while loops | done |
| 13.6 | Functions: the signature is the contract | done |
| 13.7 | Lists and dictionaries | done |
| 13.8 | Text from a file | done |
| 13.9 | Dates | done |
| 13.10 | When it breaks: reading an error | done |
| 13.11 | Tests first: the TDG loop | next |
| 13.12 | Judgment | not yet |

Update this table (and the allowed-concepts list below) whenever Musab finishes a lesson.

## 3. Allowed concepts (taught up to 13.10)

Use **only** these in project code:

- **Values & types:** `str`, `int`, `float` (never for money — use whole cents as `int`),
  `bool`, `None`. Variables. Comments with `#`.
- **Type labels everywhere:** `name: str = "..."`, parameters and return types
  (`def total(cents: list[int]) -> int:`). Code must pass Pyright in strict mode.
- **Output:** `print(...)`. String joining with `+` and `str(...)` / `int(...)` conversions.
- **Decisions:** `if` / `elif` / `else`, comparisons `== != > >= < <=`,
  `and` / `or` / `not`, empty values (`""`, `None`, `0`, `[]`).
- **Repetition:** `for` loops, `while` loops, `x += 1`.
- **List comprehension** with `if` (e.g. `[c for c in cents if c > 0]`).
- **Functions:** `def`, typed parameters, `return`, pure/deterministic functions,
  the signature as the contract.
- **Checks:** plain `assert` (raises `AssertionError` when false).
- **Lists:** indexing from 0, `len(...)`, `IndexError`, `.sort()` (in place),
  `sorted(..., key=..., reverse=True)`, `lambda` as a sort key.
- **Dictionaries:** `dict[str, str]` etc., `d["key"]`, `KeyError`, `d.get(key, default)`,
  records as dictionaries.
- **Reading a file (13.8):** `with open(path, encoding="utf-8") as f:` and
  `f.read()` to get the whole file as one `str`. (The lesson's
  `Path(...).read_text(encoding="utf-8")` is for recognising only; we use `open`.)
- **Splitting text:** `text.splitlines()` (one `str` per line), `line.split(",")`
  (one `str` per column), slicing `lines[1:]` (everything from index 1 on).
- **Cleaning text (13.8):** `text.strip()` removes blank space from both ends, including
  the invisible `\r` that Windows line endings leave behind (`"open\r" != "open"`).
- **Dates (13.9):** `from datetime import date, timedelta`. `date.fromisoformat("2026-11-06")`
  turns ISO text (year first) into a `date`; `d + timedelta(days=15)` adds days and handles
  month ends, year ends and leap years; compare dates with `< <= ==`. ISO text also sorts in
  calendar order, other formats (`"3/10/2027"`) do not. A `date` is a calendar day; a
  `datetime` is a moment that can shift with timezones — prefer `date` for day-level work.
  Check edge cases: month end, year end, leap year.
- **More dates (taught with the date commands):** `date(2026, 12, 1)` builds a date from
  three `int`s; `d.year` / `d.month` read parts back (no zero padding when printed);
  `d.weekday()` gives the day of the week as an `int` (Monday is 0, Sunday is 6);
  `d - timedelta(days=30)` subtracts days; `date.today()` reads the clock — **CLI only**
  (see the date rule in section 8).
- **Ranges:** chained comparison `start <= x <= end` (True only when `x` is between, ends
  included).
- **Finding words in a list:** `x in some_list` (`True`/`False`) and `some_list.index(x)`
  (the position; raises `ValueError` if `x` is missing, so check with `in` first).
- **Importing our own files:** `from mailroom import read_subscribers` (only our own
  project files, nothing else).
- **Command-line words:** `import sys` and `sys.argv` (a list: `[0]` is the file that
  was run, `[1]` onwards are the words typed after it). `sys` and `datetime` are the only
  modules from outside the project allowed so far.
- **The main guard:** `if __name__ == "__main__":` — code inside runs only when the file
  is run directly, not when another file imports it.
- **Errors seen so far (reading only):** `TypeError`, `ValueError`, `KeyError`,
  `IndexError`, `AssertionError`.
- **Reading a traceback (13.10):** Python's error report. The message (`KeyError: 'terms'`)
  is on the **last** line, so read from the bottom up; the word ending in `Error` names the
  kind. Each `File "...", line 21` row is one call in the chain, and the `^` marks point at
  the failing part. Skip lines about the runtime itself (e.g. `<frozen runpy>`); start at
  the first line that names one of our own files. We *read* errors; raising or catching
  them (`raise`, `try` / `except`) is still not allowed.

### Not yet allowed (ask first)

Not taught yet, so **do not use** without Musab's go-ahead: f-strings, `import` of
anything outside the project other than `sys` and `datetime`, `pathlib`, file writing,
`datetime.now()`, `strftime` / `strptime`, timezones, `try` / `except`,
`pytest`, classes, dataclasses, modules/packages, third-party libraries.

**Rule:** if something new would genuinely help, **stop and name it in one line**
(e.g. "This would be easier with f-strings — want to learn them now?"). Musab decides.
If yes, teach it first (short explanation + tiny example Musab predicts and runs), add it to
the allowed list above, then use it.

## 4. How we work: PRIMM-AI+

Every new piece of code goes through these steps:

1. **Predict** — Musab says what the code will do *before* it runs. The agent stays quiet;
   the guess is Musab's.
2. **Run** — run it (with permission) and look at the real output.
3. **Investigate** — compare the prediction with the output. The agent explains a line
   only when asked.
4. **Modify** — change one thing, predict again, run again. The agent makes the edit
   Musab describes.
5. **Make** — Musab specifies a new piece in words (what it takes, what it returns, an
   example). The agent writes code against that spec; then it is verified.

Agent rules that come with it:

- **A run or a check decides.** Never accept a total, count or result an agent
  "worked out" in chat — run the code.
- Keep every step small: one function or one change at a time.
- Explain the *why* of each line in plain words; prefer reading code together over
  dumping large files.
- Never change a check/test to make it pass. If a check looks wrong, explain and ask.
- Ask before acting (file edits, commands, git operations).

### When something breaks (13.10)

Musab reads the error **before** anyone asks for a fix:

1. **Read the message** — bottom line of the traceback; the `...Error` word says what kind.
2. **Find our first line** — the first traceback line that names a file in this project.
3. **Follow the bad value back** — at that line ask: *did this line make the bad value, or
   was it handed it?* If handed, go to the line that called it and ask again. The line
   that fails is not always the bug.
4. **Name it in one sentence** — file, line and cause (e.g. "`mailroom.py` line 21 raises
   `KeyError` because the row has no `terms` column").

Agent rules for errors:

- **When something breaks, show Musab the full error, exactly as printed, before changing
  anything** — no edits, no fixes, no reruns with changes until Musab has seen it.
- Don't explain the error until Musab has named the cause (or asks); then compare
  explanations.
- Fix exactly what Musab names. Never hide an error to make it go away (e.g. filling a
  missing value with a made-up default) — prefer stopping with a clear message that names
  what is missing, unless Musab decides otherwise.
- Predict before re-running the fix, as with any other change.

## 5. Setup

Requirements: [uv](https://docs.astral.sh/uv/) (Python 3.14 is installed and pinned by
uv via `.python-version`), Git.

```bash
uv sync                      # create .venv and install dev tools from uv.lock
uv run python main.py        # run the program
```

## 6. Commands

| What | Command |
|---|---|
| Run the program | `uv run python main.py` |
| Run any file | `uv run python path/to/file.py` |
| Subscriber report | `uv run python mailroom.py subscribers` |
| Joined in the last N days | `uv run python mailroom.py subscribers --since-days 30 [--run-date 2026-11-20]` |
| Next newsletter send | `uv run python mailroom.py next-send [--run-date 2026-11-20]` |
| Run the checks | `uv run python checks.py` |
| Type check (strict) | `uv run pyright` |
| Add a dev tool | `uv add --dev <name>` (ask first) |
| Git: see changes | `git status`, `git diff`, `git log --oneline` |

**Testing (for now):** checks are plain `assert` lines (Lesson 13.6), placed in the file
next to the function or in a `checks.py` file, run with `uv run python <file>.py`. No
output means all checks passed; a failure raises `AssertionError`. When Lesson 13.11 is
done we switch to pytest and a `tests/` folder.

**Before saying work is done:** run the program, run `uv run pyright` (must be
0 errors), and run any check files. Report the real output.

## 7. Project structure

```
mailroom-live/
├── AGENTS.md         # this file: rules, progress, commands
├── README.md         # short human intro
├── main.py           # entry point (run with uv run python main.py)
├── mailroom.py       # the mailroom's logic + its command line (subscribers, next-send)
├── checks.py         # assert checks for mailroom.py (uv run python checks.py)
├── data/
│   └── subscribers.csv
├── notes/
│   └── predictions.md  # decisions and expected results, written before the code
├── pyproject.toml    # project info + Pyright strict setting + dev tools
├── uv.lock           # exact versions (commit it, never edit by hand)
├── .python-version   # pins Python 3.14 for uv
└── .gitignore
```

Keep it flat and simple. New folders (e.g. `data/`, `tests/`) are added only when a
lesson calls for them.

## 8. Coding conventions

- Every variable that isn't obvious, every parameter and every return value gets a type
  label. Strict Pyright must pass.
- Clear names in `snake_case` (`letter_count`, not `lc`). Small functions that do one
  thing.
- Money is always whole cents in an `int`.
- **Dates: only the CLI may read today's date.** `date.today()` is called only inside the
  `if __name__ == "__main__":` block, and only when `--run-date` isn't given. Every
  function that needs "today" takes a `run_date: date` parameter instead. Never read the
  system date inside business logic. Why: a function that reads the clock gives a
  different answer tomorrow, so its checks can't use fixed expected results.
- Comments explain *why*, not *what*.
- No dead or commented-out code.
- Dependencies: only `pyright` (dev). Don't add any other without asking and explaining.

## 9. Git & GitHub — personal account only

This is a **personal** project.

- GitHub owner: **`musabhussaink`** (personal). **Never** use the business account
  `zenveus-musabhussain`.
- Repo: <https://github.com/musabhussaink/mailroom-live>
- The `gh` CLI must always run with the personal config:
  `GH_CONFIG_DIR=~/.config/gh-projects/my-project gh ...`
- Git identity and credentials are set **locally** in this repo (`.git/config`):
  `user.name=musabhussaink`, personal email, and a credential helper that uses the
  personal `gh` config. Never change global Git/GitHub config.
- Before **any** GitHub/git-remote operation (create, clone, push, pull, fetch, branch
  changes, remote config): verify `gh api user` returns `musabhussaink`, show owner,
  repo and URL, explain the operation, and **wait for Musab's explicit approval**.
  Approval for one operation does not cover the next.
- Commit only when Musab asks. Small commits, Conventional Commits style
  (`feat: ...`, `docs: ...`, `chore: ...`).
- If the account or repo owner doesn't match, stop and explain.
