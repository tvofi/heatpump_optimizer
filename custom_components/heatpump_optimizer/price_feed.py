"""The price feed: the published rows the plan is priced on, and since when their source has failed.

One object for both sources, Tibber (``tibber``) and a Home Assistant price
entity (``price_model.prices_from_entity_state``). What covers an instant is
asked here, so a list that stopped updating is no price two days on (#2229)
for any reader.
"""
from __future__ import annotations

from collections.abc import Callable, Mapping
from datetime import datetime
from typing import Any

from homeassistant.util import dt as dt_util

from .const import CONF_PRICE_ENTITY, CONF_TIBBER_TOKEN
from .entry_config import EntryConfig
from .event_watch import FeedOutage
from .price_model import (
    AUTH,
    ENTITY_EMPTY,
    NO_TOKEN,
    PriceFailure,
    entity_priced,
    known_prices_for,
    prices_from_entity_state,
)
from .plan_step import plan_step_start
from .tibber import fetch_prices


class PriceFeed:
    """One entry's published prices."""

    def __init__(self, rows: list[dict[str, Any]] | None = None) -> None:
        #: ``{total, starts_at, level}``, as the last fetch that covered its own instant gave them.
        self.rows: list[dict[str, Any]] = rows or []
        self.outage = FeedOutage()
        #: The Tibber account the prices came from (``tibber.account_of``); ``None`` until a reply names it.
        self.account: str | None = None

    def known_for(self, step_starts: list[datetime]) -> list[float]:
        """Published prices covering a leading run of ``step_starts`` (``price_model.known_prices_for``)."""
        return known_prices_for(self.rows, step_starts, dt_util.as_local)

    def spot_at(self, when: datetime) -> float | None:
        """The price alone at ``when``, or ``None`` when no row covers it.

        No list is no price, never 0.0 -- the cheapest price there is (#1644, D2-s3-01).
        """
        return next(iter(self.known_for([when])), None)

    def take(self, rows: list[dict[str, Any]], now: datetime) -> bool:
        """Hold a fetch's ``rows`` where they cover the plan step of ``now``, else keep what is held."""
        if not known_prices_for(rows, [plan_step_start(now)], dt_util.as_local):
            return False
        self.rows = rows
        return True

    def note_account(self, account: str) -> None:
        """Remember which Tibber account the prices came from."""
        self.account = account


async def pull_prices(
    session: Any,
    config: Mapping[str, Any],
    entity_state: Any = None,
    currency: Any = None,
    *,
    owner: Any = None,
    note_account: Callable[[str], None] | None = None,
) -> tuple[str, Any]:
    """`('ok', rows)` / `('fail', failure)` / `('reauth', failure)`, a :class:`PriceFailure`."""
    parsed: list[dict[str, Any]] | PriceFailure
    if entity_priced(config):
        if not config.get(CONF_PRICE_ENTITY):
            return "fail", PriceFailure("Price entity is empty", ENTITY_EMPTY)
        cfg = EntryConfig.from_mapping(config)
        parsed = prices_from_entity_state(entity_state, cfg.price_vat, cfg.price_surcharge, currency, owner=owner)
    elif token := config.get(CONF_TIBBER_TOKEN):
        parsed = await fetch_prices(session, token, currency, owner=owner, note_account=note_account)
    else:
        parsed = PriceFailure("No Tibber token configured", NO_TOKEN)
    if isinstance(parsed, PriceFailure):
        return ("reauth" if parsed.kind == AUTH else "fail"), parsed
    return "ok", parsed
