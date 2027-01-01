#!/usr/bin/env python3
"""The one reader of a home's download: the file Home Assistant's "Download
diagnostics" writes, or the bare ``hpo-debug`` bundle inside it.

Every tool that reads a home's recorded day asks here, so the wrapper, the
entity ids, the units and the price a home paid are each decided once:
``debug_ingest.py`` (is it sound), ``debug_replay.py`` and ``install_replay.py``
(replay it) and ``tools/audit/regret_oracle.py`` (what it cost).

THE IDS. A download names each entity twice: by its real id in ``config`` and in
the stored learners, and by a mask in the replay half (``replay_doc.mask_ids``).
A learner keeps the id of the sensor its evidence came from and starts again when
the configured id differs, so stores laid under the replay half as they are lose
what the home learned (D15-s2-02). ``seed_documents`` renames them to the replay
half's ids. The pairs are read off the two copies of the configuration, which
hold the same keys; an id only one copy holds has no pair.

Nothing here leaves the machine it runs on: a download is the home's own data.
"""
from __future__ import annotations

import gzip
import json
import sys
from collections.abc import Iterator
from datetime import datetime, timedelta, timezone
from pathlib import Path
from types import SimpleNamespace
from zoneinfo import ZoneInfo

ROOT = Path(__file__).resolve().parents[2]
for _p in (ROOT / "tests" / "hastub", ROOT / "custom_components"):
    if str(_p) not in sys.path:
        sys.path.insert(0, str(_p))

#: Where ``unwrap_download`` keeps the wrapper's own configuration, real ids and all.
CONFIG_KEY = "install_config"


def read_download(path: Path) -> dict:
    """The file as handed, gunzipped and parsed, with any wrapper intact: the
    reader for a harness that measures the wrapper itself."""
    raw = Path(path).read_bytes()
    return json.loads(gzip.decompress(raw) if raw[:2] == b"\x1f\x8b" else raw)


def unwrap_download(doc: dict) -> dict:
    """The bundle itself: Home Assistant's file nests it under ``data.debug``, beside
    the configuration its ids are real in (kept under ``CONFIG_KEY``). A bare bundle
    (it carries its own ``schema``) is returned as it is."""
    if isinstance(doc, dict) and "schema" not in doc and isinstance(data := doc.get("data"), dict):
        if isinstance(inner := data.get("debug"), dict):
            held = data.get("config")
            return {**inner, CONFIG_KEY: held} if isinstance(held, dict) else inner
    return doc


def load_bundle(path: Path) -> dict:
    return unwrap_download(read_download(path))


def missing_replay(bundle: dict) -> str | None:
    """Why ``bundle`` has no day to replay, or ``None`` when it has one."""
    doc = bundle.get("replay")
    if not isinstance(doc, dict):
        ran = (bundle.get("manifest") or {}).get("replay")
        return "the bundle holds no replay half" + (f" (its manifest says: {ran})" if ran else "")
    if not isinstance((doc.get("entry") or {}).get("data"), dict):
        return "the replay half holds no configuration"
    if not any(row for rows in (doc.get("states") or {}).values() for row in rows or ()):
        return "the replay half holds no recorded state"
    return None


def replay_half(bundle: dict) -> dict:
    """The replay half's document; refused by name when there is nothing in it to replay."""
    if why := missing_replay(bundle):
        raise SystemExit(f"REFUSED: {why}")
    return bundle["replay"]


def config_of(doc: dict) -> dict:
    """The configuration a replay document runs on: its options laid over its data."""
    entry = doc.get("entry") or {}
    return {**(entry.get("data") or {}), **(entry.get("options") or {})}


# --- one id map ----------------------------------------------------------------


def _pairs(real: object, masked: object) -> Iterator[tuple[str, str]]:
    """``(real id, its mask)`` of every place both copies of a configuration hold one.

    The replay half drops a household member's or a calendar's entity, which the
    wrapper redacts in place, so a list is paired without what the wrapper redacted;
    one whose lengths still differ names no pair."""
    from heatpump_optimizer.replay_doc import ENTITY_ID

    if isinstance(real, str) and isinstance(masked, str):
        if ENTITY_ID.match(real) and ENTITY_ID.match(masked):
            yield real, masked
    elif isinstance(real, dict) and isinstance(masked, dict):
        for key in real.keys() & masked.keys():
            yield from _pairs(real[key], masked[key])
    elif isinstance(real, list) and isinstance(masked, list):
        kept = [item for item in real if not (isinstance(item, str) and not ENTITY_ID.match(item))]
        if len(kept) == len(masked):
            for one, other in zip(kept, masked):
                yield from _pairs(one, other)


def id_map(bundle: dict) -> dict[str, str]:
    """Each real entity id the download's configuration holds -> its id in the replay half."""
    return dict(_pairs(bundle.get(CONFIG_KEY), config_of(bundle.get("replay") or {})))


def _renamed(node: object, names: dict[str, str]) -> object:
    if isinstance(node, str):
        return names.get(node, node)
    if isinstance(node, dict):
        return {names.get(key, key): _renamed(value, names) for key, value in node.items()}
    if isinstance(node, list):
        return [_renamed(value, names) for value in node]
    return node


def _learner_ids(node: object, keys: frozenset[str]) -> Iterator[tuple[str, str]]:
    """Every ``(config key, id)`` a store holds under a configuration key's name."""
    if isinstance(node, dict):
        for key, value in node.items():
            if key in keys and isinstance(value, str) and value:
                yield key, value
            yield from _learner_ids(value, keys)
    elif isinstance(node, list):
        for value in node:
            yield from _learner_ids(value, keys)


def seed_documents(bundle: dict) -> tuple[dict, list[str]]:
    """The bundle's store documents under the replay half's ids, and the configuration
    keys whose learner still names another sensor than the replay half does: what
    was learned on those starts again in the replay."""
    stores = bundle.get("stores") or {}
    renamed = _renamed(stores, id_map(bundle))
    config = config_of(bundle.get("replay") or {})
    keys = frozenset(key for key, value in config.items() if isinstance(value, str))
    return renamed, sorted({key for key, held in _learner_ids(renamed, keys) if held != config[key]})


# --- what the home metered and paid ----------------------------------------------


def _states(doc: dict, entity_id: str | None) -> Iterator[tuple[datetime, SimpleNamespace]]:
    """Each row of ``entity_id`` as the state it was, its attributes carried forward."""
    attributes: dict = {}
    for updated, state, attrs, _reported in (doc.get("states") or {}).get(entity_id) or ():
        attributes = attributes if attrs is None else attrs
        yield datetime.fromisoformat(updated), SimpleNamespace(state=state, attributes=attributes)


def power_kw(doc: dict) -> list[tuple[datetime, float | None]]:
    """The heat pump's recorded meter in kW, by its own unit; ``None`` where it read nothing."""
    from heatpump_optimizer.inputs import state_power_kw

    return [(at, state_power_kw(state))
            for at, state in _states(doc, config_of(doc).get("heat_pump_power_entity"))]


def _series_price(doc: dict, entity: str) -> list[tuple[datetime, float | None]]:
    """Each start the price entity published and the price the plan took for it, the
    last publication's word for each, closed where the last row ends."""
    from heatpump_optimizer.entry_config import EntryConfig
    from heatpump_optimizer.price_model import PriceFailure, prices_from_entity_state

    config, found = EntryConfig.from_mapping(config_of(doc)), {}
    for _at, state in _states(doc, entity):
        rows = prices_from_entity_state(state, config.price_vat, config.price_surcharge)
        if not isinstance(rows, PriceFailure):
            found.update({datetime.fromisoformat(row["starts_at"]): row["total"] for row in rows})
    series: list[tuple[datetime, float | None]] = sorted(found.items())
    if len(series) > 1:
        series.append((series[-1][0] + (series[-1][0] - series[-2][0]), None))
    return series


def price_per_kwh(doc: dict) -> list[tuple[datetime, float | None]]:
    """What a kWh cost before the grid fee, and since when: the mapped price entity's
    published series, its state where it publishes none, else the sensor the replay half
    names for a home that fetches its own prices. Empty with none of them."""
    from heatpump_optimizer.inputs import price_per_kwh as convert
    from heatpump_optimizer.price_model import price_feed

    entity = price_feed(config_of(doc))
    if entity and (series := _series_price(doc, entity)):
        return series
    return [(at, convert(state.state, state.attributes.get("unit_of_measurement")))
            for at, state in _states(doc, entity or doc.get("price_series_entity"))]


def metered(doc: dict, start: datetime, end: datetime) -> tuple[float | None, float | None]:
    """``(kWh, money)`` the recorded meter and price give over ``[start, end)``, the grid
    fee in the money; either is ``None`` where it was not recorded, never zero. Time
    the meter read nothing counts as neither."""
    from heatpump_optimizer.grid_fee import GridFeeSchedule

    power, price = power_kw(doc), price_per_kwh(doc)
    if not any(kw is not None for _at, kw in power):
        return None, None
    fees, config = GridFeeSchedule.from_config(config_of(doc)), config_of(doc)
    fee_rows = [(at, _number(state.state)) for at, state in _states(doc, config.get("grid_fee_entity"))]
    priced, zone = any(value is not None for _at, value in price), ZoneInfo(doc.get("time_zone") or "UTC")
    marks = sorted({at for at, _v in power + price + fee_rows if start < at < end} | {start, end})
    energy = money = 0.0
    for begin, stop in zip(marks, marks[1:]):
        kwh = (_in_force(power, begin) or 0.0) * (stop - begin).total_seconds() / 3600.0
        if kwh:
            fee = fees.interval_fee(begin.astimezone(zone), stop, _in_force(fee_rows, begin))
            energy, money = energy + kwh, money + kwh * ((_in_force(price, begin) or 0.0) + (fee or 0.0))
    return energy, money if priced else None


def _number(raw: object) -> float | None:
    from heatpump_optimizer.const import finite_float

    return finite_float(raw)


def _in_force(series: list[tuple[datetime, float | None]], at: datetime) -> float | None:
    found = None
    for when, value in series:
        if when > at:
            break
        found = value
    return found


def issued_prices(bundle: dict) -> list[list]:
    """``[step start, price]`` of every step the home planned on a published price, the
    newest solve's word for each, from the forecasts it issued; empty without any. The
    grid fee a solve adds to the market's price is taken off again: the replay adds its own."""
    from heatpump_optimizer import const, issued_forecasts
    from heatpump_optimizer.plan_step import plan_step_start

    found: dict[datetime, float] = {}
    rows = [issued_forecasts.decode_row(row, price_sources=const.PRICE_SOURCES)
            for row in bundle.get(issued_forecasts.SECTION_KEY) or ()]
    for row in sorted(rows, key=lambda item: datetime.fromisoformat(item["t"])):
        cols, step = row["cols"], timedelta(minutes=row["step_minutes"])
        at = plan_step_start(datetime.fromisoformat(row["t"])).astimezone(timezone.utc)
        for index, (known, price, fee) in enumerate(zip(
                cols["price_known"], cols["prices"], cols.get("grid_fee") or [0.0] * row["n"])):
            if known == 1 and price is not None:
                found[at + index * step] = round(price - (fee or 0.0), 4)
    return [[at.isoformat(), price] for at, price in sorted(found.items())]
