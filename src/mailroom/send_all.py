# Sending a whole plan: one by one, or at most `limit` at once with asyncio.
# Every email still goes through send_email / send_email_async, so both guards
# and every status rule hold for each one. Each email is retried only when a
# later try can succeed (see deliver.py), with its own idempotency key.
# `latency` is a wait before each request, standing in for a slow network.
# The caller hands in the client and times the run (commands.py reads the clock).
# Tested by tests/test_send_all.py.

import asyncio
import time

import httpx

from mailroom.deliver import SendResult, send_email, send_email_async
from mailroom.send import Entry


def send_one_by_one(
    client: httpx.Client,
    url: str,
    key: str,
    entries: list[Entry],
    latency: float,
    waits: list[float],
) -> list[SendResult]:
    results: list[SendResult] = []
    for entry in entries:
        # time.sleep blocks: nothing else runs while this one waits.
        time.sleep(latency)
        results = results + [
            send_email(
                client,
                url,
                key,
                entry.to,
                entry.subject,
                entry.text,
                entry.idempotency_key,
                waits,
            )
        ]
    return results


async def send_within_limit(
    gate: asyncio.Semaphore,
    client: httpx.AsyncClient,
    url: str,
    key: str,
    entry: Entry,
    latency: float,
    waits: list[float],
) -> SendResult:
    # The wait is inside the gate, so it counts as one of the sends at once.
    # So are the retries: a send keeps its place until its last try.
    async with gate:
        # await asyncio.sleep lets the other sends run while this one waits.
        await asyncio.sleep(latency)
        return await send_email_async(
            client,
            url,
            key,
            entry.to,
            entry.subject,
            entry.text,
            entry.idempotency_key,
            waits,
        )


async def send_at_once(
    client: httpx.AsyncClient,
    url: str,
    key: str,
    entries: list[Entry],
    latency: float,
    limit: int,
    waits: list[float],
) -> list[SendResult]:
    # The gate lets at most `limit` sends in at a time; the rest wait their turn,
    # so the server never gets more than `limit` requests at once.
    gate: asyncio.Semaphore = asyncio.Semaphore(limit)
    sends = [
        send_within_limit(gate, client, url, key, entry, latency, waits) for entry in entries
    ]
    # gather hands the results back in the order the sends were listed (the
    # plan's order), not the order they finished.
    return await asyncio.gather(*sends)
