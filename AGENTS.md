# AGENTS.md — mailroom-live

Read this whole file before doing anything in this project. It is the single source of
truth for how agents (Claude Code, Codex, etc.) work here.

## 1. What this project is

- **mailroom-live** is a **personal learning project**. Musab is learning programming
  fundamentals by building a small "mailroom" program in Python, step by step.
- Course: Agent Factory — *Programming Fundamentals in the AI Era* (Chapter 13)
  <https://agentfactory.panaversity.org/building-ai-workers/programming-fundamentals/>,
  then *Structuring Programs in the AI Era: Objects, Data and Async* (Chapter 14)
  <https://agentfactory.panaversity.org/building-ai-workers/structuring-programs/>
- The goal is **understanding**, not output. A small program Musab can explain line by
  line beats a big one Musab can't.
- What the mailroom program will do is decided by Musab, one feature at a time. Nothing
  is built yet beyond a hello-world entry point.

## 2. Learning progress

**Current position: finished Lesson 14.9 (Reading SDK-shaped code).**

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
| 13.11 | Tests first: the TDG loop | done |
| 13.12 | Judgment | done |
| 14.1 | Modules and packages | done |
| 14.2 | Types you write down | done |
| 14.3 | Classes and objects | done |
| 14.4 | Data models and schemas | done |
| 14.5 | What a schema holds, and what it lets through | done |
| 14.6 | Errors as design | done |
| 14.7 | JSON and REST APIs | done |
| 14.8 | Async and await | done |
| 14.9 | Reading SDK-shaped code | done |
| 14.10 | How today's tools realize it | next |

Update this table (and the allowed-concepts list below) whenever Musab finishes a lesson.

## 3. Allowed concepts (taught up to 14.9)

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
- **Slicing a string:** works like list slicing, but on the letters of one `str`:
  `line[:8]` is the first 8 letters, `line[8:]` is everything from letter 8 on.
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
- **Importing our own files:** `from mailroom.subscribers import read_subscribers` (only
  our own project files, nothing else).
- **Command-line words:** `import sys` and `sys.argv` (a list: `[0]` is the file that
  was run, `[1]` onwards are the words typed after it). `sys`, `datetime`, (from 14.2)
  `typing`, `dataclasses`, (from 14.8) `asyncio` and `time` are the only modules from
  outside the project allowed so far, plus `os` for `os.makedirs` and `os.environ.get`
  only, and the `pydantic` and `httpx` packages (see "Pydantic models", "Writing the send
  plan", "Environment variables", "httpx requests" and "Async and await" below).
- **Exit codes:** `sys.exit(1)` stops the program at once and hands the shell an exit
  code: `0` means fine, anything else means a problem (scripts and CI read it).
  `echo $?` shows the last command's exit code. Only the CLI (`commands.main`) exits.
  Ours: `0` fine, `1` the file was read but has problems (all listed), `2` the file
  can't be read at all (missing, wrong columns).
- **Text inside text:** `"](http" in line` (`True` if the text appears anywhere in the
  `str`; `not in` is the opposite) and `text.count("](http")` (how many times, as an
  `int`; use it when two on one line must count as two).
- **Joining lists:** `list_a + list_b` gives one new list with the items of both, in order.
- **The main guard:** `if __name__ == "__main__":` — code inside runs only when the file
  is run directly, not when another file imports it.
- **Errors seen so far (reading only):** `TypeError`, `ValueError`, `KeyError`,
  `IndexError`, `AssertionError`, `FileNotFoundError` (`open` on a path that doesn't
  exist; `read_subscribers` catches it at the edge and turns it into one sentence).
- **Reading a traceback (13.10):** Python's error report. The message (`KeyError: 'terms'`)
  is on the **last** line, so read from the bottom up; the word ending in `Error` names the
  kind. Each `File "...", line 21` row is one call in the chain, and the `^` marks point at
  the failing part. Skip lines about the runtime itself (e.g. `<frozen runpy>`); start at
  the first line that names one of our own files. Raising and catching errors came
  later, in 14.6 (see "Errors as design" below).
- **Tests (13.11):** a test is a small program that runs our code with chosen inputs and
  checks the outputs with `assert`. Tests are written **before** the code and must first
  fail for the right reason (the function doesn't exist yet — not a typo). pytest is the
  tool that runs Python tests and finds them in a `tests/` folder: each test is a
  `def test_<behavior>() -> None:` function in a `test_*.py` file, one behavior per test,
  named for the behavior it checks. `pytest.raises(...)`
  (a call that must stop with an error) is for recognising only (not taught yet). `git diff <commit> -- tests/` shows whether the tests changed since they
  were committed (it must print nothing).
- **Modules (14.1):** a module is one `.py` file with one job. Any name at the top level
  of a file (outside functions) can be imported by another file; our own files are
  imported by name without `.py` (`from mailroom.subscribers import read_subscribers`).
  Splitting code into more of our own modules is allowed — one job per file.
- **Our package (src layout):** a package is a folder of modules with an `__init__.py`.
  Ours is `src/mailroom/`, imported as `mailroom.<module>`. `[project.scripts]` in
  `pyproject.toml` turns `mailroom.commands:main` into the `mailroom` command, which
  `uv sync` installs, so `uv run mailroom ...` runs it.
- **Packages and dependencies (14.1):** a package is code from outside the project
  (named on pypi.org, e.g. `pydantic`); some modules, like `datetime` and `sys`, come with
  Python. Dependencies are listed in `pyproject.toml`, their exact versions are pinned in
  the lock file `uv.lock`, and `uv sync` installs them. (npm's `package.json` /
  `package-lock.json` / `npm ci` are the TypeScript twins — for recognising only.)
- **The import graph (14.1):** a picture of which file imports which. Edges are files
  where data comes in from outside (e.g. reading `data/subscribers.csv`); foundations are
  files many others import, so they are tested hardest. A file nothing imports is either
  an entry point (`commands.py`) or dead code.
- **Text or nothing (14.2):** `str | None` means "a `str`, or `None`" (e.g. a due date that
  may be missing). Pyright then makes us check for `None` before using it as a `str`.
- **Literal types (14.2):** a type that allows only exact values, e.g.
  `Terms = Literal["Net 15", "Net 30"]` (needs `from typing import Literal`). Pyright refuses
  any other value *before* the program runs, so write the allowed values into the types.
- **The checker vs. the run (14.2):** Pyright reads the code before it runs and never sees
  what arrives in a file; a run never checks type labels. So: **check raw text once, where
  it enters the program** (a small function that answers whether the text is one of the
  allowed values), and let the type checker check every line after that.
- **For recognising only (14.2):** `cast(Terms, text)` tells the checker to believe the text
  without looking — the run can still go wrong (e.g. a `KeyError`), so never use it to make
  Pyright quiet. TypeScript's `type X = {...}`, `"a" | "b"`, `Record<K, V>`,
  `text is Terms` and `as Terms` are the TypeScript twins.
- **Classes and objects (14.3):** a class is a blueprint for one kind of thing
  (`class Invoice:`); an object (instance) is one thing built from it
  (`first = Invoice("INV-1", 120000)`), and each object keeps its own data.
- **Fields and the constructor (14.3):** fields are the data each object holds
  (`number`, `cents`). The constructor `def __init__(self, number: str, cents: int) -> None:`
  runs when an object is built and fills the fields (`self.cents = cents`). Fields get type
  labels like everything else, so Pyright strict stays clean.
- **Methods and `self` (14.3):** a method is a function inside the class that works on the
  object's data, e.g. `def needs_second_approver(self) -> bool: return self.cents > 500000`.
  `self` is the object the method was called on (`first.needs_second_approver()`).
  Check the exact boundary: 500000 cents is *not* over the limit.
- **Private fields (14.3):** a leading underscore (`self._by_id`) means "only this class's
  own methods use it"; other code calls the methods instead.
- **Composition over inheritance (14.3):** a class may hold another object as a field and
  use it ("has a"), e.g. `book.vendors.name("V005")`. Prefer this. Inheritance
  (`class InvoiceBook(VendorDirectory):`, "is a kind of") is **for recognising only**; when
  you see it, ask whether "is a kind of" is really true.
- **Reading a class (14.3):** read a class you didn't write by its fields and the
  one-sentence job of each method. TypeScript's `class`, `constructor`, `this`, `#private`
  fields, `extends` and `new` are the TypeScript twins.
- **Dataclasses (added with Musab's go-ahead, not from a lesson):**
  `from dataclasses import dataclass`, then `@dataclass(frozen=True)` on a class that only
  lists typed fields (`email: str`, `joined_on: date`). Python writes the `__init__`, a
  readable print form and `==` (field by field). `frozen=True` means a field can't be
  changed once the object is made (changing one stops with an error). Used for records
  such as `Subscriber`; a class with its own methods (like `Issue`) is written by hand.
- **Building an object with named words:** `Subscriber(first_name="Ayesha", ...)` names
  each field, so the order can't be mixed up (like `timedelta(days=15)`).
- **`is None` (added with this change):** `x is None` / `x is not None` is how Python
  checks for `None`; after the check, Pyright knows `x` is a `str`.
- **Replacing text (added with this change):** `text.replace("{{first_name}}", "Ayesha")`
  gives a new `str` with every match swapped; the original `text` is unchanged.
- **Schemas and data models (14.4):** a schema is a written description of what valid
  data looks like: which fields, which types, which values (e.g. "amount: whole cents,
  zero or more"). A data model is the record type that goes with it (like `Subscriber`).
  Write the two in one place, so they can't drift apart.
- **Validate at the edge (14.4):** check every record once, where it enters the program
  (the edges from 14.1, e.g. `read_subscribers`), and pass on only what the check hands
  back. A check either returns the trusted, typed record or says what is wrong. Code
  after the edge can then rely on the record, as long as nothing changes it later without
  checking again. Tests cover the rows we can see; a checked rule also covers next month's
  rows.
- **Pydantic models (14.4, installed with Musab's go-ahead):** Pydantic is the Python
  schema library: a model is a class whose fields are the rules, so the model class is
  both the schema and the data model. `Subscriber` in `subscribers.py` is one:
  `class Subscriber(BaseModel):` with `model_config = ConfigDict(frozen=True)` (can't be
  changed once made), `email: EmailStr` (a real email address; needs the `email` extra),
  `group: Group` (a `Literal` of our three groups), `joined_on: date` (ISO text becomes a
  real `date`, anything else is refused) and `consent: str = Field(min_length=1)` (not
  empty). `Subscriber.model_validate(fields)` checks one record and returns the
  `Subscriber`, or stops with a `ValidationError`; `error.errors()` lists each broken rule
  with its field (`detail["loc"][0]`) and message (`detail["msg"]`).
  `class Subscriber(BaseModel):` is how Pydantic is used, not inheritance we design;
  writing our own `class X(Parent):` is still not allowed.
  TypeScript's twin is Zod: `z.object({...})`, `z.int().min(0)`, `.safeParse(value)`
  (`result.success`, `result.data`) and `z.infer<typeof Schema>` (recognising only).
- **`try` / `except` (taught early with Musab's go-ahead, then covered in 14.6):**
  `try:` runs a block; if it stops with the named error, `except ValidationError as error:`
  runs instead, with the error in `error`. Use it only at the edge, to turn a refused
  record into an answer ("rejected, with the reason"); catch only the one error you
  expect, never a bare `except:`, and never use it to hide a problem.
- **Schema rules as a checklist (14.5):** a schema rule is one of five kinds: a
  pattern (text must have a shape, e.g. `INV-8301`), a real date (refuses `2026-13-02`
  and Feb 30), one of a fixed set (a `Literal`), a whole number zero or more (refuses
  negatives, decimals and `"$4,825.00"`), and may be empty (`str | None`). Read each
  field's rule against what you would check at the door. A refused record gives one
  problem per broken rule, each naming the field and the rule.
- **What a schema can't see (14.5):** a schema checks one record at a time, so a rule
  that needs other records or other data (e.g. "this vendor is in the vendor list",
  "no email signs up twice") is written as our own code after the schema. A schema
  checks shape, not meaning: `48250` cents where `482500` was meant passes, so keep our
  own totals and tests.
- **Coercion: what the library fixes before checking (14.5):** Pydantic changes some
  values before it checks them by default, e.g. the text `"482500"` (even `" 482500 "`)
  becomes the `int` `482500`; non-number text, blank text and `4825.5` are refused.
  Zod (TypeScript) refuses text where a number belongs and changes nothing. Before
  trusting a rule, find out what the library lets through by converting it, and test
  those values.
- **JSON Schema (14.5, recognising only):** both libraries can write a schema out as
  JSON Schema (e.g. the amount rule becomes `"type": "integer", "minimum": 0`). It comes
  back in Chapter 17 (tool inputs for AI models).
- **Errors as design (14.6):** an exception is an error that stops the normal flow of
  the program. `raise ValueError("amount must be zero or more")` stops a function on
  purpose (use Python's own error kinds; writing our own error class needs inheritance,
  still not allowed); nothing after the `raise` runs. Catching does not fix an error: it
  is the place where code decides what to do about it, so catch only where the code can
  do something useful. A run that stops on an error gives exit code `1`.
- **Refuse loudly, collect everything (14.6):** refuse bad data at the edge, before
  anything is calculated from it. Don't stop at the first bad row: collect every problem
  in a `list[str]` and report them all together, each naming the row/record, the field
  and what is allowed (e.g. `line 5  INV-8304  amountCents must be zero or more`), then a
  count (`11 valid, 4 errors`). Never fail silently: a catch block must never turn an
  error into a default value (a blank amount becoming `0`). Refusing has a cost (one bad
  row stops the run), so stop-everything vs. set-bad-rows-aside is decided per task,
  by what a bad row would cost; check early that the rule itself is right.
- **Reviewing error handling (14.6):** for every `try`, ask "which error is this for, and
  what does it do about it?" If the answer is nothing, remove it. A bare `except:` and
  `pass` ("do nothing") are the first shapes to question. TypeScript's `throw new
  Error(...)`, `try { } catch (error) { }` and the empty `catch { }` are the twins
  (recognising only).
- **APIs and requests (14.7):** an API is how one program asks another for data; a REST
  API does it over HTTP. A request goes to a URL: `localhost` is our own computer, `4010`
  the port, `/invoices` the endpoint, and the query string adds options after `?`, joined
  with `&` (`?status=open&page=2`). The method says what the request does: `GET` reads,
  `POST` creates. Every response has a status code and a body.
- **Headers and API keys (14.7):** a header is a labeled extra on a request or response
  (e.g. `X-API-Key: ...` on the request, `Content-Type: application/json` on the
  response). An API key lives in an environment variable (a `.env` file that git
  ignores; `.env.example` shows the shape), never in code, tests or commits: a committed
  key is leaked even after it is deleted, because git keeps history.
- **JSON (14.7):** the text format most APIs answer in: objects `{...}`, arrays `[...]`,
  quoted strings, plain numbers, `true` / `false` / `null`. JSON has no date type, so a
  date arrives as text, and field names are the API's own (`vendorId`, not
  `vendor_id`).
- **Status codes (14.7):** check the status before reading the body; a body that arrived
  is not a success (a `401` or `503` body holds an error, not data). `200` read the body;
  `400` fix the request; `401` check the key; `404` check the endpoint (none of these
  three gets better by retrying); `429` and `503` wait, then retry a small number of
  times. Retrying forever is a bug.
- **Pagination (14.7):** an API sends a page at a time (`page`, `pages` in the body).
  Read page 1 to learn the page count, then fetch every other page; reading only page 1
  is a silent bug.
- **Don't trust the other program's shape (14.7):** validate every response body with
  the model at the edge before using it (as in 14.4), even when the tests pass: tests
  against a fake API can share the code's wrong guess (e.g. `vendor_id` vs `vendorId`).
  The live run is the real picture.
- **For recognising only (14.7):** the lesson's Python client uses `httpx.get(...)` and
  reads the key with `os.environ["AP_API_KEY"]`; TypeScript's `fetch`, `await
  response.json()` and `process.env.AP_API_KEY` are the twins. Our code now uses httpx
  and `os.environ.get` (see the next three entries); `os.environ["..."]` stays for
  recognising only.
- **Writing the send plan (added with Musab's go-ahead for `mailroom send --dry-run`):**
  `os.makedirs("outbox", exist_ok=True)` makes the folder (and does nothing if it is
  already there). `with open(path, "w", encoding="utf-8") as f:` opens a file for
  writing, and `f.write(text)` puts `text` in it; `"w"` empties the file first, so each
  run replaces the old plan. A Pydantic model turns itself into JSON text with
  `plan.model_dump_json(indent=2)` (`indent=2` puts each field on its own line); a
  `date` becomes ISO text. Only `commands.py` writes files.
- **JSON read from a file is outside data (with the send plan):** even a file our own
  program wrote can be edited by hand, left half-written or come from an older version,
  so it goes through a model too: `SendPlan.model_validate_json(text)` checks the JSON
  text and returns the `SendPlan`, or stops with a `ValidationError`.
- **Environment variables (taught with Musab's go-ahead for `mailroom send-one`):**
  `os.environ.get("RESEND_API_URL", "http://localhost:4000")` reads a variable the
  shell hands the program, or the default when it is **missing**. A variable set to
  nothing (`RESEND_API_URL= uv run ...`) gives `""`, not the default, so check the value
  you got. `NAME=value command` sets it for that one command. Only `commands.py` reads
  the environment (like the clock); other modules get the values passed in.
- **httpx requests (taught with send-one; httpx installed with Musab's go-ahead):**
  `httpx.get(url, headers={...})` and `httpx.post(url, headers={...}, json={...})`
  send a request and wait for the answer (`json=` turns a dict into a JSON body).
  `response.status_code` is an `int`, `response.text` the body as a `str`. Our code
  sends through an `httpx.Client` handed in by the caller (`client.post(...)`), opened
  with `with httpx.Client() as client:` in `commands.py`. The key goes in the header
  `Authorization: Bearer <key>`. `422` means the body broke the server's rules (fix the
  request, like `400`). `httpx.TransportError` means no answer came back at all (server
  not running, timed out); we catch it at the edge and turn it into one sentence.
- **What the practice server really does (live runs, 2026-12-04):** it answers `404`
  for a missing email whatever key is sent, `422` for a missing body field (naming only
  the first one), and accepted a wrong key without a `401`. So our `401` handling is
  tested only against the fake server. It does honor `Idempotency-Key`: the same key
  and body again gives `200` with the first email's id and sends nothing new; the same
  key with a different body gives `409` (`invalid_idempotent_request`).
- **Retrying with growing waits (taught with the retry change):** try again only when a
  later try can succeed: no answer at all (no connection, a timeout), `429`, or a `5xx`.
  Wait a little longer before each new try (`RETRY_WAITS = [0.5, 1.0]` in `deliver.py`:
  at most 3 tries), then stop and report the last answer. Tests pass waits of `0`.
- **Idempotency keys (taught with the retry change):** a retry is only safe if sending
  twice can't deliver twice: when a try times out we can't tell whether it arrived. An
  `Idempotency-Key` header names the email; the server sends it once per key and
  answers every repeat with the same id. Ours is the issue file's name and the
  recipient (`issue-01:ayesha.khan@example.com`), never the subject, so a changed email
  under an old key gets a `409` instead of going out again.
- **A fake server for tests (`httpx.MockTransport`, taught with send-one):**
  `httpx.Client(transport=httpx.MockTransport(handle))` sends every request to our own
  function `handle(request: httpx.Request) -> httpx.Response` instead of the network,
  so tests need no server. `httpx.Response(200, text='{"id": "abc"}')` builds the
  answer; the handler can also record each request so the test checks what was sent
  (`request.method`, `str(request.url)`, `request.headers["Authorization"]`). Passing
  a method as a value (`MockTransport(self.handle)`) works like passing a `lambda` as a
  sort key.
- **Async and await (14.8):** most of a send is *waiting* for the server. `async def`
  makes a function that can pause; `await` marks each place it pauses (`await
  asyncio.sleep(0.3)`, `await client.post(...)`), and while one waits, others run.
  Calling an `async def` gives a coroutine (work not started yet); `asyncio.run(...)`
  starts the async part from ordinary code (in `commands.py`, and in tests, so tests stay
  plain functions with no extra pytest plugin). `time.sleep(0.3)` blocks: nothing else
  runs during it. An async function can only be awaited from another async function.
  TypeScript's `async` / `await` and `Promise.all` are the twins (recognising only).
- **Running many at once with a limit (14.8, used by `mailroom send --at-once N`):**
  `asyncio.gather(*sends)` runs a list of coroutines together and hands back their
  results **in the order they were listed**, not the order they finished (`*` hands the
  list's items over one by one). `gate = asyncio.Semaphore(5)` plus `async with gate:`
  lets at most 5 in at a time; the rest wait their turn. Why limit: a server (and our
  computer) can take only so many requests at once, and too many get refused (`429`) or
  slow everything down. `httpx.AsyncClient` is the async twin of `httpx.Client`
  (`async with httpx.AsyncClient() as client:`, `await client.post(...)`), and
  `MockTransport` takes an `async def handle(...)` for it in tests.
- **Timing a run (with `--latency`):** `time.perf_counter()` is a stopwatch reading in
  seconds (a `float`); the difference between two readings is how long the code between
  them took. It is a clock, so only `commands.py` reads it. `int(seconds * 1000)` turns
  it into whole milliseconds for printing.
- **Latency:** the wait before each answer arrives. `--latency 0.3` waits 0.3 seconds
  before each request, standing in for a slow network, so the difference between one by
  one and at once is easy to see. Seconds are a `float` (allowed: this isn't money).
- **SDKs (14.9):** an SDK is a company's package that makes the requests for us and
  waits for the answers. Read it by its shapes first, then check what it covers and what
  we still have to add at our edge.
- **The five SDK shapes (14.9, recognising only):** name each shape and say in one line
  what it does for the caller.
  1. **Client class** (from 14.3): one object holds the connection and settings
     (`client = ApClient(...)`; TypeScript `new ApClient(...)`).
  2. **Async method** (from 14.8): `await client.vendors()` (same in TypeScript).
  3. **Generator:** a function with `yield` hands back items one at a time, e.g. one
     page after another; read with `async for invoice in client.invoices():`
     (TypeScript `function*` / `yield`, read with `for await`). A `break` stops it early,
     so later pages are never fetched.
  4. **Context manager:** `async with ApClient(...) as client:` closes what it opened on
     the way out, even after an error or a `break` (TypeScript `await using client = ...`).
  5. **Wrapper / decorator:** the `@retry_once` line above a function wraps it in extra
     behavior, such as retrying (`@dataclass` is one too; TypeScript
     `withRetry(() => ...)`).
- **Checking an SDK against what we know (14.9):** ask what each wrapper does, for which
  errors, how many times, and which methods it goes around. Then check it against
  14.4–14.8: does it validate each answer's shape, retry only `429` / `503` (never a
  4xx like `401`), set a time limit on every call, and close what it opens? Whatever it
  leaves out (the schema, a deadline) is ours to add at the edge.

### Not yet allowed (ask first)

Not taught yet, so **do not use** without Musab's go-ahead: f-strings, `import` of
anything outside the project other than `sys`, `datetime`, `typing.Literal`,
`dataclasses.dataclass`, `os` (for `os.makedirs` and `os.environ.get`), `asyncio`, `time`,
`pydantic` and `httpx`, `pathlib`, `datetime.now()`,
`strftime` / `strptime`, timezones, `cast`, any other `os` use,
file writing outside `commands.py`, inheritance (writing
`class X(Parent):` ourselves), third-party libraries other than `pydantic` and `httpx`,
reading `.env` files (e.g. `python-dotenv`), network calls to anything but the local
practice server, `async` / `await` beyond the shapes above (task groups, timeouts,
cancellation), writing our own generators (`yield`, `async for` over our own function)
or decorators (`@something` other than `@dataclass`), pytest features beyond plain test functions
and `assert` (fixtures, `parametrize`, `pytest.raises`).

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
   example). From 13.11 on, Make follows the TDG loop below: tests first, then code.

Agent rules that come with it:

- **A run or a check decides.** Never accept a total, count or result an agent
  "worked out" in chat — run the code.
- Keep every step small: one function or one change at a time.
- Explain the *why* of each line in plain words; prefer reading code together over
  dumping large files.
- Never change a check/test to make it pass. If a check looks wrong, explain and ask.
- Ask before acting (file edits, commands, git operations).
- **Read the import graph before the functions (14.1).** When reading code, first mark
  where data comes in from outside, then read the foundations, then the rest.
- **Approve a package only after checking it (14.1).** Before suggesting any new
  dependency, answer three questions: Is the name spelled exactly right? Is it the real,
  well-known package and not a look-alike? Is it needed at all? Show its pypi.org page
  and say what the project would use it for. Before any install command, list exactly
  which packages it will install so Musab can compare names before approving.

### Tests first: the TDG loop (13.11)

TDG = Test-Driven Generation. Every new function is built this way:

1. **Musab decides the cases** — the inputs that define "correct" and the answer each must
   give. This list is Musab's.
2. **The agent writes them as tests** — Musab reads each test against the list.
3. **Run the tests; they must fail** — because the code doesn't exist yet. Check they fail
   for the right reason. Then commit the failing tests (when Musab asks).
4. **The agent writes the code; run the tests again** — Musab reads the result, and runs
   `git diff <commit> -- tests/` to confirm the tests weren't touched (must print nothing).
   Passing tests then go to Musab's review and a commit.

Choosing cases: cover each rule/branch, the edges (month end, year end, leap day for
dates; empty input) and at least one input that must be rejected.

Agent rules for tests:

- **Musab decides the test cases and their answers.** The agent may *suggest* edge
  cases, never the answers. If an answer looks wrong, stop and tell Musab.
- **Never change an expected answer to make a test pass.** If the code fails, fix the
  code. A test changes only when Musab decides the test itself was wrong.
- A test that passes before the code exists tests nothing — say so and stop.
- **Passing is evidence, not proof.** Still read the lines that carry a rule before
  accepting the code.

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
uv run mailroom              # run the program (prints its usage)
```

`mailroom send-one` talks to the local practice email server (the `emulate` package
from npm; stop it with Ctrl+C):

```bash
npx emulate@0.12.3 start --service resend   # serves http://localhost:4000
```

It reads two
environment variables (`.env.example` shows them; real values never go in git):

| Variable | Default | What |
|---|---|---|
| `RESEND_API_URL` | `http://localhost:4000` | the server's address; anything but `localhost` is refused |
| `RESEND_API_KEY` | `re_practice` | the key, sent as `Authorization: Bearer <key>` |

## 6. Commands

| What | Command |
|---|---|
| Run the program | `uv run mailroom` (prints its usage) |
| Run any file | `uv run python path/to/file.py` |
| Subscriber report | `uv run mailroom subscribers [--run-date 2026-11-20]` (bad rows: lists every problem and exits 1) |
| Joined in the last N days | `uv run mailroom subscribers --since-days 30 [--run-date 2026-11-20]` |
| Next newsletter send | `uv run mailroom next-send [--run-date 2026-11-20]` |
| Check an issue against `docs/email-rules.md` | `uv run mailroom check docs/issue-01.md` (prints each problem and exits 1, or prints `OK` and exits 0) |
| Import new signups | `uv run mailroom import data/new-signups.csv [--run-date 2026-11-20]` (prints `line N  field: message` per problem and a `2 good, 6 problems in ...` line, exits 1 if any; a missing file or wrong columns prints one sentence and exits 2) |
| Plan a send (dry run) | `uv run mailroom send docs/issue-01.md --dry-run [--run-date 2026-12-07]` (checks the issue first: problems print and exit 1, no plan; otherwise writes `outbox/plan.json`, one entry per subscriber. Without `--dry-run` it refuses and exits 2) |
| Send the whole plan (practice server) | `uv run mailroom send docs/issue-01.md --run-date 2026-12-07 --latency 0.3 [--at-once 5]` (builds the plan like `--dry-run`, waits the latency before each request, sends one by one, or at most N at once with `--at-once N`; retries no answer / `429` / `5xx` up to 3 tries, each email with its own idempotency key, so a second run sends nothing new; prints each failed recipient and `Sent 24 of 24 emails ... in N ms`, exits 1 if any failed. A bad `--latency` / `--at-once` or a non-localhost server exits 2) |
| Send one email (practice server) | `uv run mailroom send-one docs/issue-01.md --to delivered@resend.dev` (refuses a non-localhost server or a recipient outside `@example.com` / `@resend.dev` and exits 2; issue problems exit 1; otherwise prints the status code and id, reads the email back and prints its status. `{{first_name}}` becomes `there`. Retries like `send`; the key is `issue-01:<address>`, so sending again gives the same id, and the same key with a changed issue gets a `409`) |
| Run the tests | `uv run pytest` (add `-v` to see each test's name) |
| Type check (strict) | `uv run pyright` |
| Add a dev tool | `uv add --dev <name>` (ask first) |
| Git: see changes | `git status`, `git diff`, `git log --oneline` |

**Testing:** the old `checks.py` asserts are now pytest tests in `tests/` (one test per
behavior, named for that behavior). Run them with `uv run pytest` from the project folder
(the tests read `data/subscribers.csv` by a relative path). pytest prints a dot or
`PASSED` per test and a summary line; a failing test shows its name and the `assert`
that failed. New tests follow the TDG loop in section 4.

**Before saying work is done:** run the program, run `uv run pyright` (must be
0 errors), and run `uv run pytest` (all must pass). Report the real output.

## 7. Project structure

```
mailroom-live/
├── AGENTS.md         # this file: rules, progress, commands
├── README.md         # short human intro
├── src/
│   └── mailroom/             # the package: one module per job
│       ├── __init__.py       # marks the folder as a package
│       ├── subscribers.py    # the Subscriber model, reading/importing rows, counting, dates
│       ├── issue.py          # the Issue class: reading an issue file, personalize()
│       ├── checks.py         # the rules in docs/email-rules.md
│       ├── send.py           # the send plan: one filled-in email per subscriber
│       ├── deliver.py        # sending one email to the practice server and reading it back
│       ├── send_all.py       # sending a whole plan: one by one, or at most N at once
│       └── commands.py       # the command line: the only module that prints
├── tests/
│   ├── test_mailroom.py      # subscribers, dates and option_value (uv run pytest)
│   ├── test_issue.py         # the Issue class: its links and personalize()
│   ├── test_check_subject.py # the Subject line rule
│   ├── test_check_issue.py   # every rule in docs/email-rules.md together
│   ├── test_signups.py       # reading a file into good subscribers and problems (line + field)
│   ├── test_send.py          # the send plan: 24 entries, nothing unfilled, no plan on a bad issue
│   ├── test_deliver.py       # send-one: both guards, what is sent, the answers (fake server)
│   ├── test_send_all.py      # sending at once: the order is kept, never more than 5, really 5 together
│   ├── test_retry.py         # retrying only no answer / 429 / 5xx, at most 3 tries, one key per email
│   └── data/
│       ├── wrong-columns.csv # a file whose header is wrong, for the exit-2 test
│       └── short-row.csv     # one row with 5 columns between two good rows
├── docs/
│   ├── email-rules.md    # the rules every newsletter issue must follow
│   └── issue-01.md       # the first issue
├── data/
│   ├── subscribers.csv
│   └── new-signups.csv   # new signups to import (some rows are meant to be rejected)
├── outbox/           # plan.json from `mailroom send --dry-run` (made by each run, not in git)
├── notes/
│   ├── predictions.md  # decisions and expected results, written before the code
│   └── sdk_send_one.py # send-one again with the Resend SDK, to compare (nothing imports it)
├── pyproject.toml    # project info + mailroom command + build + Pyright + pytest + dev tools
├── uv.lock           # exact versions (commit it, never edit by hand)
├── .python-version   # pins Python 3.14 for uv
├── .env.example      # the environment variables send-one reads (no real values)
└── .gitignore        # also keeps .env out of git
```

Keep it flat and simple. New folders (e.g. `data/`, `tests/`) are added only when a
lesson calls for them.

## 8. Coding conventions

- **Every function has type hints** on every parameter and its return value (in `src/`
  and `tests/`), and every variable that isn't obvious gets a type label.
- **Pyright must be clean:** `uv run pyright` (strict mode) reports `0 errors` before work
  is called done. When Pyright flags a call, fix the call, not the hint — the hint is the
  contract.
- Clear names in `snake_case` (`letter_count`, not `lc`). Small functions that do one
  thing.
- **One module per job.** Each file in `src/mailroom/` does one job (subscribers and
  dates, the issue, the checks, the commands). New code goes in the module whose job it
  is; a new job gets a new module.
- **Data from outside goes through the model before any code uses it.** Every row read
  from a file (or, later, an API or a form) is checked with `Subscriber.model_validate`
  (or the matching model) right where it comes in. Code after that uses only what the
  model hands back. A refused row becomes a `Problem` (line, field, message) that the
  commands report; it is never passed on, never patched with a made-up value.
- **JSON read from a file is outside data: it goes through a model too.** Any JSON the
  program reads (e.g. `outbox/plan.json`, even though our own program wrote it) is
  checked with the matching model's `model_validate_json` right where it is read, and
  only what the model hands back is used.
- **Report every problem with its row.** Reading a file checks every row, even after a
  bad one, and returns the good records *and* every problem, each naming its file line
  (the header is line 1) and field. A row with the wrong number of columns (5 or 7) is
  one problem with field `columns` (`expected 6 columns, found 5`), not a crash. The
  commands print all problems at once and exit 1, so the whole file can be fixed in one go.
- **No traceback for a user's mistake.** A missing file or wrong columns is the user's
  mistake, not a bug: the reader returns one plain sentence (`stopped_because`) and the
  commands print it and exit 2. Tracebacks are for bugs in our code.
- **The model checks the shape. Our own rules check the meaning.** The model holds only
  rules that one row can answer on its own and that never change with the day (a real
  email, one of our groups, a real date, consent given). Rules about what a value means
  for us go in our own code after the model, on the record it hands back: e.g.
  `our_rules_problems` in `subscribers.py` refuses an email outside `@example.com` and a
  `joined_on` after the run date. The date rule can't live in the model: the row doesn't
  carry the run date, and the model must not read the clock.
- **Pass Subscriber and Issue objects around, never raw rows or raw text.** Only the
  reading code (`row_fields` / `check_row` / `read_subscribers` in `subscribers.py`, `parse_issue` / `read_issue` in
  `issue.py`) looks at columns or raw lines. Every other function takes a
  `list[Subscriber]` or an `Issue` and reads named fields (`subscriber.group`,
  `issue.links`). Why: a typo in a field name is caught by Pyright before the program
  runs, and column positions live in one place.
- **Only the commands module prints.** `commands.py` is the only place that calls
  `print(...)`, `sys.exit(...)` and writes files (`outbox/plan.json`). Every other module returns values, so the tests can
  check them.
- **The key and the address come from the environment.** `RESEND_API_KEY` and
  `RESEND_API_URL` are read with `os.environ.get` only in `commands.py`, then passed in
  as parameters. A key is never written in code, tests or commits; tests use a fake
  server and need neither.
- **Sending works only against localhost.** `check_server_url` in `deliver.py` refuses
  any server whose host isn't exactly `localhost` (so `127.0.0.1`,
  `localhost.evil.com`, `https://api.resend.com` and `""` are all refused), and
  `check_recipient` refuses anyone outside `@example.com` / `@resend.dev`. Both run
  inside `send_email` / `get_email`, so no caller can skip them. Never loosen either
  guard without Musab's go-ahead.
- **Handle each status on purpose. Never retry a 4xx.** Every status code we expect
  gets its own branch and its own plain message: in `deliver.py` a `422` shows the
  server's own `message` (read through the `ServerError` model), a `409` says the
  idempotency key was already used for a different email, a `404` from `get_email`
  names the unknown id, and no connection says the practice server is not running and
  how to start it. Any other status shows `server answered <code>: <body>`.
  `send_email` and `send_email_async` share one `send_result`, so both handle every
  status the same way.
- **Retry only what can succeed later.** A send is tried again only after no
  connection, a timeout, a `429` or a `5xx` (`can_succeed_later` in `deliver.py`), at
  most 3 tries, with growing waits (`RETRY_WAITS`). A 4xx (`400`, `401`, `404`, `409`,
  `422`) means the request itself is wrong, so sending it again gets the same answer: it
  is never retried, and tests check it is sent exactly once. Never retry forever, and
  never add a retry anywhere else (`get_email` is not retried).
- **Every send has an idempotency key.** Every `POST /emails` carries an
  `Idempotency-Key` header, the same on every try of that email, so a retry can never
  send an email twice. The key comes from `idempotency_key(issue_path, to)` in
  `send.py` (the issue file's name and the recipient, never the subject), is stored on
  each plan `Entry` (and in `outbox/plan.json`), and is a required parameter of
  `send_email` / `send_email_async`, so no send can leave it out. Checked live on
  2026-12-04: send-one twice gave the same id and one email; the same key with another
  subject got a `409`; the whole plan sent twice added 24 emails, then 0.
- **Send with a limit on how many at once.** Sending many emails together always goes
  through an `asyncio.Semaphore` (`send_at_once` in `send_all.py`, `--at-once N`, 1 or
  more), never a bare `gather` over the whole list: the practice server, and any real
  one, can take only so many requests at once. Results come back in the plan's order, so
  each result still lines up with its recipient. The wait (`--latency`) and every retry
  sit inside the limit, and every send still goes through both guards. Tests check
  the order, the limit and that the limit is really reached, against a slow fake
  server. Checked live on 2026-12-04 with
  `--latency 0.3`: one by one about 7.4 s, `--at-once 5` about 1.6 s, and each of the 24
  subscribers got exactly one email per run.
- Money is always whole cents in an `int`.
- **Dates: only the CLI may read today's date.** `date.today()` is called only inside
  `main()` in `commands.py`, and only when `--run-date` isn't given. Every
  function that needs "today" takes a `run_date: date` parameter instead. Never read the
  system date inside business logic. Why: a function that reads the clock gives a
  different answer tomorrow, so its tests can't use fixed expected results.
- Comments explain *why*, not *what*.
- No dead or commented-out code.
- Dependencies: `pydantic[email]` (the schema library; `email` adds `email-validator`
  for `EmailStr`), `httpx` (the HTTP client for send-one, and its `MockTransport` for
  tests; installed 2026-12-04 with Musab's go-ahead), `pyright` and `pytest` (both dev),
  `resend==2.53.3` (dev, the official Resend SDK, only for `notes/sdk_send_one.py`; it
  brings `requests`, `urllib3` and `charset-normalizer`; pinned to a release over two
  weeks old; installed 2026-12-04 with Musab's go-ahead), plus the build backend
  `uv_build` (uv's own; it installs the package so `uv run mailroom` works). Don't add
  any other without asking and explaining.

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
