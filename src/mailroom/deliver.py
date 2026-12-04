# Delivering: sending one email to the practice email server and reading it back.
# send_email_async is the same send for code that runs many at once (send_all.py).
# This is an edge: the server's answers come in from outside, so every body goes
# through a model before it is used. Both guards run inside the functions that
# send, so no caller can skip them.
# The caller hands in the httpx.Client, so tests can use a fake server.
# Tested by tests/test_deliver.py.

from dataclasses import dataclass

import httpx
from pydantic import BaseModel, ConfigDict, EmailStr, Field, ValidationError

FROM_ADDRESS: str = "onboarding@resend.dev"
# Sending works only against a server on this computer, never a real email
# service, so a wrong RESEND_API_URL can't send real email.
ALLOWED_HOST: str = "localhost"
# The "@" is part of each ending, so x@resend.dev.evil.com and
# x@mail.example.com don't match.
ALLOWED_ENDINGS: list[str] = ["@example.com", "@resend.dev"]
# The practice server is the emulate package from npm; this is how it starts.
START_COMMAND: str = "npx emulate@0.12.3 start --service resend"


class Recipient(BaseModel):
    model_config = ConfigDict(frozen=True)

    # EmailStr refuses anything that isn't one real address, e.g. two joined
    # with a comma.
    address: EmailStr


# The server's answer to POST /emails.
class SentEmail(BaseModel):
    model_config = ConfigDict(frozen=True)

    id: str = Field(min_length=1)


# The part of the server's answer to GET /emails/{id} that we use; the other
# fields it sends are ignored.
class EmailStatus(BaseModel):
    model_config = ConfigDict(frozen=True)

    status: str = Field(min_length=1)


# The part of an error answer we show. Only the 422 branch reads it.
class ServerError(BaseModel):
    model_config = ConfigDict(frozen=True)

    message: str = Field(min_length=1)


# status_code is None when no answer came back at all.
@dataclass(frozen=True)
class SendResult:
    status_code: int | None
    email_id: str | None
    problem: str


@dataclass(frozen=True)
class EmailStatusResult:
    status_code: int | None
    status: str | None
    problem: str


def check_server_url(url: str) -> str:
    # "" means allowed; otherwise one sentence saying why not.
    refused: str = (
        "refusing to send: the server address must be http://localhost, got '"
        + url
        + "'"
    )
    try:
        host: str = httpx.URL(url).host
    except httpx.InvalidURL:
        return refused
    if host != ALLOWED_HOST:
        return refused
    return ""


def check_recipient(to: str) -> str:
    # "" means allowed; otherwise one sentence saying why not.
    refused: str = (
        "refusing to send to '" + to + "': only @example.com and @resend.dev are allowed"
    )
    try:
        recipient: Recipient = Recipient.model_validate({"address": to})
    except ValidationError:
        return refused
    for ending in ALLOWED_ENDINGS:
        if recipient.address[-len(ending) :] == ending:
            return ""
    return refused


def email_body(to: str, subject: str, text: str) -> dict[str, str]:
    return {"from": FROM_ADDRESS, "to": to, "subject": subject, "text": text}


def auth_headers(key: str) -> dict[str, str]:
    return {"Authorization": "Bearer " + key}


def server_said(response: httpx.Response) -> str:
    return "server answered " + str(response.status_code) + ": " + response.text


def not_running(url: str) -> str:
    return "the practice server is not running at " + url + ". Start it with: " + START_COMMAND


def refused_email(response: httpx.Response) -> str:
    # The body is outside data too; without a message we show it as it came.
    try:
        error: ServerError = ServerError.model_validate_json(response.text)
    except ValidationError:
        return server_said(response)
    return "the server refused the email: " + error.message


def send_guard_problem(url: str, to: str) -> str:
    # "" means both guards allow it; otherwise the first refusal.
    problem: str = check_server_url(url)
    if problem == "":
        problem = check_recipient(to)
    return problem


def send_result(response: httpx.Response) -> SendResult:
    # Shared by send_email and send_email_async, so both handle every status
    # the same way.
    # Each status on purpose, and never a retry: a 4xx means the request itself
    # is wrong, so sending it again gets the same answer.
    if response.status_code == 422:
        return SendResult(
            status_code=response.status_code, email_id=None, problem=refused_email(response)
        )
    # Check the status before reading the body: an error body is not an email.
    if response.status_code != 200:
        return SendResult(
            status_code=response.status_code, email_id=None, problem=server_said(response)
        )
    try:
        sent: SentEmail = SentEmail.model_validate_json(response.text)
    except ValidationError:
        return SendResult(
            status_code=response.status_code,
            email_id=None,
            problem="the answer has no email id: " + response.text,
        )
    return SendResult(status_code=response.status_code, email_id=sent.id, problem="")


def send_email(
    client: httpx.Client, url: str, key: str, to: str, subject: str, text: str
) -> SendResult:
    guard_problem: str = send_guard_problem(url, to)
    if guard_problem != "":
        return SendResult(status_code=None, email_id=None, problem=guard_problem)
    try:
        response: httpx.Response = client.post(
            url + "/emails", headers=auth_headers(key), json=email_body(to, subject, text)
        )
    # Any failure to talk to the server at all: refused, timed out, cut off.
    except httpx.TransportError:
        return SendResult(status_code=None, email_id=None, problem=not_running(url))
    return send_result(response)


# The same send for an httpx.AsyncClient: while this one waits for its answer,
# other sends can run.
async def send_email_async(
    client: httpx.AsyncClient, url: str, key: str, to: str, subject: str, text: str
) -> SendResult:
    guard_problem: str = send_guard_problem(url, to)
    if guard_problem != "":
        return SendResult(status_code=None, email_id=None, problem=guard_problem)
    try:
        response: httpx.Response = await client.post(
            url + "/emails", headers=auth_headers(key), json=email_body(to, subject, text)
        )
    except httpx.TransportError:
        return SendResult(status_code=None, email_id=None, problem=not_running(url))
    return send_result(response)


def get_email(client: httpx.Client, url: str, key: str, email_id: str) -> EmailStatusResult:
    guard_problem: str = check_server_url(url)
    if guard_problem != "":
        return EmailStatusResult(status_code=None, status=None, problem=guard_problem)
    try:
        response: httpx.Response = client.get(
            url + "/emails/" + email_id, headers=auth_headers(key)
        )
    # Any failure to talk to the server at all: refused, timed out, cut off.
    except httpx.TransportError:
        return EmailStatusResult(status_code=None, status=None, problem=not_running(url))
    # The practice server answers 404 for an id it doesn't have; never retried.
    if response.status_code == 404:
        return EmailStatusResult(
            status_code=response.status_code,
            status=None,
            problem="unknown email id '" + email_id + "': the server has no email with it",
        )
    if response.status_code != 200:
        return EmailStatusResult(
            status_code=response.status_code, status=None, problem=server_said(response)
        )
    try:
        email: EmailStatus = EmailStatus.model_validate_json(response.text)
    except ValidationError:
        return EmailStatusResult(
            status_code=response.status_code,
            status=None,
            problem="the answer has no status: " + response.text,
        )
    return EmailStatusResult(status_code=response.status_code, status=email.status, problem="")
