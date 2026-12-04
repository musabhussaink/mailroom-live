# Tests for retrying a send and its idempotency key.
# Musab decided the cases and their answers: retry only after no connection, a
# timeout, a 429 or a 5xx; at most 3 tries; never a 4xx; a 409 gets its own
# message; every try sends the same Idempotency-Key; the waits grow (0.5 s, 1 s).
# The tests pass waits of 0, so they run fast. A ScriptedServer answers each
# request with the next answer on its list and records every request, so
# "n tries" means it saw exactly n requests.
# Run with: uv run pytest

import asyncio

import httpx

from mailroom.deliver import RETRY_WAITS, SendResult, send_email, send_email_async

SERVER_URL: str = "http://localhost:4000"
KEY: str = "re_practice"
IDEMPOTENCY_KEY: str = "issue-01:delivered@resend.dev"
NO_WAITS: list[float] = [0.0, 0.0]
SENT_BODY: str = '{"id": "abc-123"}'
USED_KEY_BODY: str = (
    '{"statusCode": 409, "name": "invalid_idempotent_request",'
    ' "message": "The idempotency key was used with a different request"}'
)


class ScriptedServer:
    # answers: one per request, in order: "no connection", "timeout", or a
    # status code as text ("200", "503", ...).
    def __init__(self, answers: list[str]) -> None:
        self.answers: list[str] = answers
        self.requests: list[httpx.Request] = []

    def answer(self, request: httpx.Request) -> httpx.Response:
        self.requests = self.requests + [request]
        next_answer: str = self.answers[len(self.requests) - 1]
        if next_answer == "no connection":
            raise httpx.ConnectError("connection refused", request=request)
        if next_answer == "timeout":
            raise httpx.ReadTimeout("timed out", request=request)
        if next_answer == "200":
            return httpx.Response(200, text=SENT_BODY)
        if next_answer == "409":
            return httpx.Response(409, text=USED_KEY_BODY)
        return httpx.Response(int(next_answer), text='{"message": "answer ' + next_answer + '"}')

    async def answer_async(self, request: httpx.Request) -> httpx.Response:
        return self.answer(request)

    def client(self) -> httpx.Client:
        return httpx.Client(transport=httpx.MockTransport(self.answer))

    def async_client(self) -> httpx.AsyncClient:
        return httpx.AsyncClient(transport=httpx.MockTransport(self.answer_async))


def send_through(server: ScriptedServer) -> SendResult:
    return send_email(
        server.client(),
        SERVER_URL,
        KEY,
        "delivered@resend.dev",
        "Hello",
        "Hi there",
        IDEMPOTENCY_KEY,
        NO_WAITS,
    )


async def send_through_async(server: ScriptedServer) -> SendResult:
    async with server.async_client() as client:
        return await send_email_async(
            client,
            SERVER_URL,
            KEY,
            "delivered@resend.dev",
            "Hello",
            "Hi there",
            IDEMPOTENCY_KEY,
            NO_WAITS,
        )


# Answers that can succeed later are tried again


def test_a_200_first_is_sent_in_1_try() -> None:
    server: ScriptedServer = ScriptedServer(["200"])
    result: SendResult = send_through(server)
    assert result.email_id == "abc-123"
    assert len(server.requests) == 1


def test_a_503_then_200_is_sent_in_2_tries() -> None:
    server: ScriptedServer = ScriptedServer(["503", "200"])
    result: SendResult = send_through(server)
    assert result.email_id == "abc-123"
    assert result.problem == ""
    assert len(server.requests) == 2


def test_two_429s_then_200_is_sent_in_3_tries() -> None:
    server: ScriptedServer = ScriptedServer(["429", "429", "200"])
    result: SendResult = send_through(server)
    assert result.email_id == "abc-123"
    assert len(server.requests) == 3


def test_three_500s_stop_after_3_tries_and_name_the_last_answer() -> None:
    server: ScriptedServer = ScriptedServer(["500", "500", "500"])
    result: SendResult = send_through(server)
    assert result.email_id is None
    assert "500" in result.problem
    assert len(server.requests) == 3


def test_no_connection_then_200_is_sent_in_2_tries() -> None:
    server: ScriptedServer = ScriptedServer(["no connection", "200"])
    result: SendResult = send_through(server)
    assert result.email_id == "abc-123"
    assert len(server.requests) == 2


def test_a_timeout_then_200_is_sent_in_2_tries() -> None:
    server: ScriptedServer = ScriptedServer(["timeout", "200"])
    result: SendResult = send_through(server)
    assert result.email_id == "abc-123"
    assert len(server.requests) == 2


def test_no_connection_3_times_says_not_running_after_3_tries() -> None:
    server: ScriptedServer = ScriptedServer(["no connection", "no connection", "no connection"])
    result: SendResult = send_through(server)
    assert result.email_id is None
    assert "not running" in result.problem
    assert len(server.requests) == 3


# A 4xx means the request itself is wrong: never tried again


def test_a_422_is_tried_once() -> None:
    server: ScriptedServer = ScriptedServer(["422", "200"])
    send_through(server)
    assert len(server.requests) == 1


def test_a_401_is_tried_once() -> None:
    server: ScriptedServer = ScriptedServer(["401", "200"])
    send_through(server)
    assert len(server.requests) == 1


def test_a_409_is_tried_once_and_says_the_key_was_used_for_another_email() -> None:
    server: ScriptedServer = ScriptedServer(["409", "200"])
    result: SendResult = send_through(server)
    assert result.email_id is None
    assert "already used for a different email" in result.problem
    assert len(server.requests) == 1


# The idempotency key


def test_every_try_sends_the_same_idempotency_key() -> None:
    server: ScriptedServer = ScriptedServer(["503", "no connection", "200"])
    send_through(server)
    keys: list[str] = [request.headers["Idempotency-Key"] for request in server.requests]
    assert keys == [IDEMPOTENCY_KEY, IDEMPOTENCY_KEY, IDEMPOTENCY_KEY]


# The async send retries the same way


def test_async_send_503_then_200_is_sent_in_2_tries() -> None:
    server: ScriptedServer = ScriptedServer(["503", "200"])
    result: SendResult = asyncio.run(send_through_async(server))
    assert result.email_id == "abc-123"
    assert len(server.requests) == 2


# The waits


def test_the_waits_grow() -> None:
    assert RETRY_WAITS == [0.5, 1.0]
