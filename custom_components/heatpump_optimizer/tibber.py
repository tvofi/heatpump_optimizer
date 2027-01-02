"""The one Tibber client: what setup asks a token and what every cycle asks for prices.

Both go through the same request (:func:`_ask`) and the same reading of the
reply (:func:`reply_failure`), so a token refused in one place is refused in
the other. Tibber refuses a token in two ways: by HTTP status (401, 403), and
by an ``UNAUTHENTICATED`` error inside a 200 or 400 reply (D10-s1-02).
"""
from __future__ import annotations

import hashlib
import json
import logging
from collections.abc import Callable, Mapping
from typing import Any

import aiohttp

from .log_latch import log_held
from .price_model import (
    AUTH,
    HTTP_STATUS,
    NO_HOMES,
    NO_PRICES,
    SEVERAL_HOMES,
    PriceFailure,
    keep_plausible_rows,
    price_bound,
    price_rows,
)

_LOGGER = logging.getLogger(__name__)

TIBBER_API_URL = "https://api.tibber.com/v1-beta/gql"

#: What setup and reauthentication ask: enough to judge the token and name its user.
TOKEN_QUERY = "{ viewer { name userId } }"

_ROW = "{ total startsAt level }"


def _price_query(resolution: str = "") -> str:
    return (
        "{ viewer { userId homes { currentSubscription { "
        f"priceInfo{resolution} {{ current {_ROW} today {_ROW} tomorrow {_ROW} }} }} }} }} }}"
    )


TIBBER_PRICE_QUERY = _price_query()
TIBBER_PRICE_QUERY_QUARTER = _price_query("(resolution: QUARTER_HOURLY)")


async def _ask(session: Any, token: str, query: str, timeout_s: float) -> tuple[int, Any]:
    """Send ``query``; the reply's status and, for a 200 or 400, its decoded body."""
    headers = {
        "Authorization": f"Bearer {token}",
        "Content-Type": "application/json",
    }
    async with session.post(
        TIBBER_API_URL,
        data=json.dumps({"query": query}),
        headers=headers,
        timeout=aiohttp.ClientTimeout(total=timeout_s),
    ) as resp:
        if resp.status == 200:
            return resp.status, await resp.json()
        if resp.status != 400:
            return resp.status, None
        try:
            return resp.status, await resp.json()
        except Exception as err:  # noqa: BLE001 - a 400 without a JSON body is a plain 400
            _LOGGER.debug("Tibber's HTTP 400 had no readable body: %s", type(err).__name__)
            return resp.status, None


def _field(node: Any, key: str) -> Any:
    """``node[key]``, or ``None`` where ``node`` is no mapping or has no such key."""
    return node.get(key) if isinstance(node, Mapping) else None


def _error_code(error: Any) -> Any:
    """The code a GraphQL error carries, if any."""
    return _field(_field(error, "extensions"), "code")


def reply_failure(status: int, body: Any) -> PriceFailure | None:
    """What is wrong with a reply, or ``None``: the one reading setup and the cycle share."""
    errors = _field(body, "errors")
    refused = status in (200, 400) and isinstance(errors, list) and any(
        _error_code(error) == "UNAUTHENTICATED" for error in errors
    )
    if refused or status in (401, 403):
        return PriceFailure(f"Tibber refused the token (HTTP {status}); reauthentication started", AUTH, status)
    if status != 200:
        return PriceFailure(f"Tibber API error: {status}", HTTP_STATUS, status)
    if not isinstance(body, Mapping):
        return PriceFailure("Tibber API returned no data", NO_PRICES)
    if errors:
        return PriceFailure(f"Tibber API errors: {errors}")
    return None


def account_of(body: Any, entry_id: str) -> str | None:
    """A digest of entry ``entry_id`` and the user a reply speaks for, or ``None`` where it names none."""
    user = _field(_field(_field(body, "data"), "viewer"), "userId")
    return hashlib.sha256(f"tibber:{entry_id}:{user}".encode()).hexdigest()[:32] if isinstance(user, str) and user else None


async def check_token(session: Any, token: str, account: str | None = None, entry_id: str = "") -> str:
    """Tibber's word on ``token``: "ok", "invalid_auth", "wrong_account" or "cannot_connect".

    The distinction matters at 03:00 with the router rebooting: a network
    failure must not tell the user their token is wrong -- retyping a correct
    token fixes nothing, and the message sends them to the wrong place. So only
    Tibber's own refusal may say "invalid", and only a reply that names a
    viewer may say "ok"; everything else is a connectivity answer.
    ``account`` is the mark entry ``entry_id`` holds the token to, where it is known.
    """
    status, body = await _ask(session, token, TOKEN_QUERY, 10)
    failure = reply_failure(status, body)
    errors = _field(body, "errors")
    # An error without a code, to a query that asks for nothing but the user, is about the token too.
    uncoded = status == 200 and isinstance(errors, list) and bool(errors) and not any(_error_code(e) for e in errors)
    if uncoded or (failure is not None and failure.kind == AUTH):
        return "invalid_auth"
    if failure is not None or not isinstance(_field(_field(body, "data"), "viewer"), Mapping):
        _LOGGER.debug("Tibber token check answered HTTP %s without a verdict", status)
        return "cannot_connect"
    return "wrong_account" if account and account_of(body, entry_id) not in (None, account) else "ok"


def _subscription(homes: Any) -> Any:
    """The first home's subscription, else the only one any home holds (#5188).

    Prices differ by area, so several others are named by position, never guessed.
    """
    if not isinstance(homes, list) or not homes:
        return PriceFailure("No homes found in Tibber data", NO_HOMES)
    held = {n: s for n, home in enumerate(homes, 1) if (s := _field(home, "currentSubscription"))}
    if 1 not in held and len(held) > 1:
        seen = ", ".join(map(str, held))
        return PriceFailure(
            f"Tibber homes {seen} of the account have a subscription and "
            "the first has none; no home was chosen",
            SEVERAL_HOMES, homes=seen,
        )
    return next(iter(held.values()), None)


def prices_from_tibber_payload(
    data: Any,
    currency: Any = None,
    *,
    owner: Any = None,
    latch_key: str = "implausible_price_rows",
) -> list[dict[str, Any]] | PriceFailure:
    """Tibber JSON to `{total, starts_at, level}` rows, or a failure reason, whatever its shape."""
    failure = reply_failure(200, data)
    if failure is not None:
        return failure
    subscription = _subscription(_field(_field(_field(data, "data"), "viewer"), "homes"))
    if isinstance(subscription, PriceFailure):
        return subscription
    if not subscription:
        # The API answered and the account holds no contract: a successful
        # fetch of nothing, not an API error (pinned in tests/features.py).
        return []
    info = _field(subscription, "priceInfo")
    prices = keep_plausible_rows(
        [row for day in ("today", "tomorrow") for row in price_rows(_field(info, day))],
        price_bound(currency), owner=owner, latch_key=latch_key,
    )
    # R10 D1-s3-01 (#2233): a subscription with no usable row is a failed
    # fetch, never an empty success -- an HTTP 200 with empty days used to
    # replace a good series.
    return prices or PriceFailure("Tibber returned no usable price rows", NO_PRICES)


async def fetch_prices(
    session: Any, token: str, currency: Any = None, *, owner: Any = None, note_account: Callable[[str], None] | None = None,
) -> list[dict[str, Any]] | PriceFailure:
    """The account's price rows: quarter hours, else the hours where the quarters read as no price.

    ``note_account`` is told which account (:func:`account_of`) a reply with prices spoke for.
    """
    reason: PriceFailure | None = None
    for query, latch_key in (
        (TIBBER_PRICE_QUERY_QUARTER, "implausible_price_rows_quarter"),
        (TIBBER_PRICE_QUERY, "implausible_price_rows"),
    ):
        status, body = await _ask(session, token, query, 15)
        failure = reply_failure(status, body)
        if failure is not None and (status != 200 or failure.kind == AUTH):
            # A refused token is its own class; else the first query's reason stays the text.
            return failure if reason is None or failure.kind == AUTH else PriceFailure(reason, HTTP_STATUS, status)
        parsed = prices_from_tibber_payload(body, currency, owner=owner, latch_key=latch_key)
        if not isinstance(parsed, PriceFailure):
            if reason is None:
                log_held(owner, "implausible_price_rows", False)
            if note_account is not None and (account := account_of(body, owner.entry_id)) is not None:
                note_account(account)
            return parsed
        reason = parsed
    return reason or PriceFailure("Tibber returned no usable price rows", NO_PRICES)
