# Tests for sending one email (uv run mailroom send-one <issue> --to <address>).
# The cases come from Musab's spec: send only to localhost, only to
# @example.com or @resend.dev, the key as a Bearer header, then read the email
# back. Musab said "go ahead" before deciding the cases, so the agent picked
# them and their answers; they are Musab's to review.
# Nothing here needs the practice server: every client talks to a FakeServer
# (httpx.MockTransport), which answers what the test chose and records what
# it was sent.
# Run with: uv run pytest

import httpx

from mailroom.deliver import (
    EmailStatusResult,
    SendResult,
    check_recipient,
    check_server_url,
    email_body,
    get_email,
    send_email,
)
from mailroom.issue import read_issue
from mailroom.send import fill_text

SERVER_URL: str = "http://localhost:4000"
KEY: str = "re_practice"
IDEMPOTENCY_KEY: str = "issue-01:delivered@resend.dev"
NO_WAITS: list[float] = [0.0, 0.0]


class FakeServer:
    def __init__(self, status_code: int, body: str) -> None:
        self.status_code: int = status_code
        self.body: str = body
        self.requests: list[httpx.Request] = []

    def handle(self, request: httpx.Request) -> httpx.Response:
        self.requests = self.requests + [request]
        return httpx.Response(self.status_code, text=self.body)

    def client(self) -> httpx.Client:
        return httpx.Client(transport=httpx.MockTransport(self.handle))


def refuse_connection(request: httpx.Request) -> httpx.Response:
    # What httpx does when nothing is listening on the port.
    raise httpx.ConnectError("connection refused", request=request)


def send_to(server: FakeServer, url: str, to: str) -> SendResult:
    return send_email(server.client(), url, KEY, to, "Hello", "Hi there", IDEMPOTENCY_KEY, NO_WAITS)


# The address guard


def test_localhost_is_allowed() -> None:
    assert check_server_url("http://localhost:4000") == ""


def test_127_0_0_1_is_refused() -> None:
    assert check_server_url("http://127.0.0.1:4000") != ""


def test_a_look_alike_of_localhost_is_refused() -> None:
    assert check_server_url("http://localhost.evil.com:4000") != ""


def test_the_real_resend_api_is_refused() -> None:
    assert check_server_url("https://api.resend.com") != ""


def test_an_empty_address_is_refused() -> None:
    assert check_server_url("") != ""


# The recipient guard


def test_resend_dev_recipient_is_allowed() -> None:
    assert check_recipient("delivered@resend.dev") == ""


def test_example_com_recipient_is_allowed() -> None:
    assert check_recipient("ayesha.khan@example.com") == ""


def test_other_domain_recipient_is_refused() -> None:
    assert check_recipient("someone@gmail.com") != ""


def test_a_look_alike_of_resend_dev_is_refused() -> None:
    assert check_recipient("x@resend.dev.evil.com") != ""


def test_two_addresses_in_one_are_refused() -> None:
    assert check_recipient("someone@gmail.com,b@example.com") != ""


def test_an_empty_recipient_is_refused() -> None:
    assert check_recipient("") != ""


# What is sent


def test_body_has_from_to_subject_and_text() -> None:
    assert email_body("delivered@resend.dev", "Hello", "Hi there") == {
        "from": "onboarding@resend.dev",
        "to": "delivered@resend.dev",
        "subject": "Hello",
        "text": "Hi there",
    }


def test_send_posts_to_emails_with_the_key_as_bearer() -> None:
    server: FakeServer = FakeServer(200, '{"id": "abc-123"}')
    send_to(server, SERVER_URL, "delivered@resend.dev")
    assert len(server.requests) == 1
    assert server.requests[0].method == "POST"
    assert str(server.requests[0].url) == "http://localhost:4000/emails"
    assert server.requests[0].headers["Authorization"] == "Bearer re_practice"


def test_send_posts_the_email_body_as_json() -> None:
    server: FakeServer = FakeServer(200, '{"id": "abc-123"}')
    send_to(server, SERVER_URL, "delivered@resend.dev")
    expected: httpx.Request = httpx.Request(
        "POST",
        SERVER_URL,
        json=email_body("delivered@resend.dev", "Hello", "Hi there"),
    )
    assert server.requests[0].content == expected.content


# What comes back from sending


def test_send_returns_the_status_code_and_id() -> None:
    server: FakeServer = FakeServer(200, '{"id": "abc-123"}')
    result: SendResult = send_to(server, SERVER_URL, "delivered@resend.dev")
    assert result.status_code == 200
    assert result.email_id == "abc-123"
    assert result.problem == ""


def test_send_to_a_refused_address_sends_nothing() -> None:
    server: FakeServer = FakeServer(200, '{"id": "abc-123"}')
    result: SendResult = send_to(server, "https://api.resend.com", "delivered@resend.dev")
    assert result.problem != ""
    assert result.email_id is None
    assert len(server.requests) == 0


def test_send_to_a_refused_recipient_sends_nothing() -> None:
    server: FakeServer = FakeServer(200, '{"id": "abc-123"}')
    result: SendResult = send_to(server, SERVER_URL, "someone@gmail.com")
    assert result.problem != ""
    assert result.email_id is None
    assert len(server.requests) == 0


def test_send_with_a_401_gives_a_problem_and_no_id() -> None:
    server: FakeServer = FakeServer(
        401, '{"statusCode": 401, "name": "invalid_api_key", "message": "API key is invalid"}'
    )
    result: SendResult = send_to(server, SERVER_URL, "delivered@resend.dev")
    assert result.status_code == 401
    assert result.email_id is None
    assert result.problem != ""


def test_send_with_a_200_but_no_id_gives_a_problem() -> None:
    server: FakeServer = FakeServer(200, '{"message": "ok"}')
    result: SendResult = send_to(server, SERVER_URL, "delivered@resend.dev")
    assert result.status_code == 200
    assert result.email_id is None
    assert result.problem != ""


def test_send_when_the_server_is_not_running_gives_a_problem() -> None:
    client: httpx.Client = httpx.Client(transport=httpx.MockTransport(refuse_connection))
    result: SendResult = send_email(
        client,
        SERVER_URL,
        KEY,
        "delivered@resend.dev",
        "Hello",
        "Hi there",
        IDEMPOTENCY_KEY,
        NO_WAITS,
    )
    assert result.status_code is None
    assert result.email_id is None
    assert result.problem != ""


# Reading the email back


def test_get_email_asks_for_that_id_with_the_key() -> None:
    server: FakeServer = FakeServer(200, '{"id": "abc-123", "status": "delivered"}')
    get_email(server.client(), SERVER_URL, KEY, "abc-123")
    assert len(server.requests) == 1
    assert server.requests[0].method == "GET"
    assert str(server.requests[0].url) == "http://localhost:4000/emails/abc-123"
    assert server.requests[0].headers["Authorization"] == "Bearer re_practice"


def test_get_email_returns_its_status() -> None:
    server: FakeServer = FakeServer(200, '{"id": "abc-123", "status": "delivered"}')
    result: EmailStatusResult = get_email(server.client(), SERVER_URL, KEY, "abc-123")
    assert result.status_code == 200
    assert result.status == "delivered"
    assert result.problem == ""


def test_get_email_that_does_not_exist_gives_a_problem() -> None:
    server: FakeServer = FakeServer(
        404, '{"statusCode": 404, "name": "not_found", "message": "Email not found"}'
    )
    result: EmailStatusResult = get_email(server.client(), SERVER_URL, KEY, "missing-id")
    assert result.status_code == 404
    assert result.status is None
    assert result.problem != ""


def test_get_email_from_a_refused_address_sends_nothing() -> None:
    server: FakeServer = FakeServer(200, '{"id": "abc-123", "status": "delivered"}')
    result: EmailStatusResult = get_email(
        server.client(), "https://api.resend.com", KEY, "abc-123"
    )
    assert result.problem != ""
    assert len(server.requests) == 0


# Each failure on purpose. Musab's acceptance: a 422 shows the server's
# message and is never retried, a 404 says the id is unknown, and no
# connection says the practice server is not running and how to start it.
# The agent picked the exact wording; it is Musab's to review.


def test_send_with_a_422_shows_the_servers_message() -> None:
    server: FakeServer = FakeServer(
        422,
        '{"statusCode": 422, "name": "validation_error",'
        ' "message": "Missing required field: subject"}',
    )
    result: SendResult = send_to(server, SERVER_URL, "delivered@resend.dev")
    assert result.status_code == 422
    assert result.email_id is None
    assert result.problem == "the server refused the email: Missing required field: subject"


def test_send_with_a_422_is_never_retried() -> None:
    server: FakeServer = FakeServer(
        422,
        '{"statusCode": 422, "name": "validation_error",'
        ' "message": "Missing required field: subject"}',
    )
    send_to(server, SERVER_URL, "delivered@resend.dev")
    assert len(server.requests) == 1


def test_send_with_a_422_and_no_message_shows_the_raw_answer() -> None:
    server: FakeServer = FakeServer(422, "oops")
    result: SendResult = send_to(server, SERVER_URL, "delivered@resend.dev")
    assert result.status_code == 422
    assert result.problem == "server answered 422: oops"


def test_get_email_with_a_404_says_the_id_is_unknown() -> None:
    server: FakeServer = FakeServer(
        404, '{"statusCode": 404, "name": "not_found", "message": "Email not found"}'
    )
    result: EmailStatusResult = get_email(server.client(), SERVER_URL, KEY, "missing-id")
    assert result.problem == "unknown email id 'missing-id': the server has no email with it"


def test_get_email_with_a_404_is_never_retried() -> None:
    server: FakeServer = FakeServer(
        404, '{"statusCode": 404, "name": "not_found", "message": "Email not found"}'
    )
    get_email(server.client(), SERVER_URL, KEY, "missing-id")
    assert len(server.requests) == 1


def test_send_with_no_server_says_how_to_start_it() -> None:
    client: httpx.Client = httpx.Client(transport=httpx.MockTransport(refuse_connection))
    result: SendResult = send_email(
        client,
        SERVER_URL,
        KEY,
        "delivered@resend.dev",
        "Hello",
        "Hi there",
        IDEMPOTENCY_KEY,
        NO_WAITS,
    )
    assert result.problem == (
        "the practice server is not running at http://localhost:4000."
        " Start it with: npx emulate@0.12.3 start --service resend"
    )


def test_get_email_with_no_server_says_how_to_start_it() -> None:
    client: httpx.Client = httpx.Client(transport=httpx.MockTransport(refuse_connection))
    result: EmailStatusResult = get_email(client, SERVER_URL, KEY, "abc-123")
    assert result.problem == (
        "the practice server is not running at http://localhost:4000."
        " Start it with: npx emulate@0.12.3 start --service resend"
    )


# The text of the one email


def test_one_email_greets_there_and_fills_every_placeholder() -> None:
    text: str = fill_text(read_issue("docs/issue-01.md"), "there")
    assert "Hi there," in text
    assert "{{" not in text
