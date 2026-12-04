# Tests for sending a whole plan at most N at once (mailroom send --at-once N).
# The two cases are Musab's: the results keep the plan's order, and never more
# than 5 requests run at once.
# Nothing here needs the practice server: the client talks to a SlowFakeServer
# (httpx.MockTransport with an async handler), which waits before answering and
# counts how many requests are inside it at the same moment.
# The tests are plain functions; asyncio.run(...) runs the async part.
# Run with: uv run pytest

import asyncio

import httpx

from mailroom.deliver import SendResult
from pydantic import BaseModel

from mailroom.send import Entry
from mailroom.send_all import send_at_once

SERVER_URL: str = "http://localhost:4000"
KEY: str = "re_practice"
NO_LATENCY: float = 0.0
NO_WAITS: list[float] = [0.0, 0.0]


# The part of a sent body the fake server reads: who it is for.
class SentTo(BaseModel):
    to: str


class SlowFakeServer:
    def __init__(self, seconds_by_address: dict[str, float]) -> None:
        # How long the server takes to answer each recipient.
        self.seconds_by_address: dict[str, float] = seconds_by_address
        self.in_flight: int = 0
        self.most_at_once: int = 0

    async def handle(self, request: httpx.Request) -> httpx.Response:
        self.in_flight += 1
        if self.in_flight > self.most_at_once:
            self.most_at_once = self.in_flight
        # The body we sent is checked like any other JSON; "from" is ignored.
        sent: SentTo = SentTo.model_validate_json(request.content)
        await asyncio.sleep(self.seconds_by_address[sent.to])
        self.in_flight -= 1
        # The id is the recipient, so a test can see whose answer is where.
        return httpx.Response(200, text='{"id": "' + sent.to + '"}')

    def client(self) -> httpx.AsyncClient:
        return httpx.AsyncClient(transport=httpx.MockTransport(self.handle))


def entries_for(addresses: list[str]) -> list[Entry]:
    return [
        Entry(to=address, subject="Hello", text="Hi there", idempotency_key="test:" + address)
        for address in addresses
    ]


def reader_addresses(count: int) -> list[str]:
    addresses: list[str] = []
    number: int = 1
    while number <= count:
        addresses = addresses + ["reader" + str(number) + "@example.com"]
        number += 1
    return addresses


async def send_through(
    server: SlowFakeServer, entries: list[Entry], limit: int
) -> list[SendResult]:
    async with server.client() as client:
        return await send_at_once(client, SERVER_URL, KEY, entries, NO_LATENCY, limit, NO_WAITS)


def test_at_once_keeps_the_plan_order() -> None:
    addresses: list[str] = reader_addresses(7)
    # The first reader is answered slowest and the last fastest, so the answers
    # finish in reverse order; the results must still follow the plan.
    seconds: dict[str, float] = {}
    position: int = 0
    while position < len(addresses):
        seconds[addresses[position]] = 0.01 * (len(addresses) - position)
        position += 1
    server: SlowFakeServer = SlowFakeServer(seconds)
    results: list[SendResult] = asyncio.run(
        send_through(server, entries_for(addresses), 5)
    )
    assert [result.email_id for result in results] == addresses


def test_at_once_never_runs_more_than_5() -> None:
    addresses: list[str] = reader_addresses(12)
    seconds: dict[str, float] = {}
    for address in addresses:
        seconds[address] = 0.02
    server: SlowFakeServer = SlowFakeServer(seconds)
    asyncio.run(send_through(server, entries_for(addresses), 5))
    assert server.most_at_once <= 5


def test_at_once_really_runs_5_together() -> None:
    # The test above would also pass for code that sends one at a time; this one
    # doesn't: with 12 to send and a limit of 5, 5 must be in flight together.
    addresses: list[str] = reader_addresses(12)
    seconds: dict[str, float] = {}
    for address in addresses:
        seconds[address] = 0.02
    server: SlowFakeServer = SlowFakeServer(seconds)
    asyncio.run(send_through(server, entries_for(addresses), 5))
    assert server.most_at_once == 5
