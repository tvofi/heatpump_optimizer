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
from bisect import bisect_right
from collections.abc import Iterator
from datetime import datetime, timedelta, timezone
from operator import itemgetter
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
        manifest = bundle.get("manifest")
        ran = manifest.get("replay") if isinstance(manifest, dict) else None
        return "the bundle holds no replay half" + (f" (its manifest says: {ran})" if ran else "")
    entry, states = doc.get("entry"), doc.get("states")
    if not isinstance(entry, dict) or not isinstance(entry.get("data"), dict):
        return "the replay half holds no configuration"
    if not isinstance(states, dict) or not any(states.values()):
        return "the replay half holds no recorded state"
    return None


def replay_half(bundle: dict) -> dict:
    """The replay half's document; refused by name when there is nothing in it to replay."""
    if why := missing_replay(bundle):
        raise SystemExit(f"REFUSED: {why}")
    return bundle["replay"]


def config_of(doc: dict) -> dict:
    """The configuration a replay document runs on: its options, where it has any, laid
    over its data."""
    entry = doc["entry"]
    return {**entry["data"], **(entry.get("options") or {})}


def lacking_lines(doc: dict) -> list[str]:
    """What a replay of ``doc`` runs without, each by its masked id: the mapped inputs with
    no recorded row, the set-points whose range or step no row states, and what the
    download itself names. An entity that states no step is written in whole steps, one
    with no range anywhere: at home as well, where the entity states none there."""
    from heatpump_optimizer.replay_doc import unstated

    states, out = doc["states"], []
    silent = [eid for eid in doc.get("inputs") or () if not states.get(eid)]
    out.append(f"RESULT inputs_without_a_row={','.join(silent) or 'none'} unit=identifier")
    for eid in doc.get("inputs") or ():
        if states.get(eid) and (keys := unstated(eid, states[eid], None)):
            out.append(f"NOT STATED {eid}: {', '.join(keys)}")
    told = {name: held for name, held in (doc.get("withheld") or {}).items() if held}
    return [*out, f"RESULT withheld={json.dumps(told, sort_keys=True)}"]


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
    return dict(_pairs(bundle.get(CONFIG_KEY), config_of(replay_half(bundle))))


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
    if not bundle.get("stores"):
        return {}, []
    renamed = _renamed(bundle["stores"], id_map(bundle))
    config = config_of(bundle["replay"])
    keys = frozenset(key for key, value in config.items() if isinstance(value, str))
    return renamed, sorted({key for key, held in _learner_ids(renamed, keys) if held != config[key]})


# --- what the home metered and paid ----------------------------------------------


def _states(doc: dict, entity_id: str | None) -> Iterator[tuple[datetime, SimpleNamespace]]:
    """Each row of ``entity_id`` as the state it was, its attributes carried forward."""
    attributes: dict = {}
    for updated, state, attrs, _reported in doc["states"].get(entity_id, ()):
        attributes = attributes if attrs is None else attrs
        yield datetime.fromisoformat(updated), SimpleNamespace(state=state, attributes=attributes)


def power_kw(doc: dict) -> list[tuple[datetime, float | None]]:
    """The heat pump's recorded meter in kW, by its own unit; ``None`` where it read nothing.

    A reading ends where the integration would call it stale: while Home Assistant is off
    the recorder writes no row, and the last one must not stand until it is back. A meter
    that reports on change alone has no such age, here as there."""
    from heatpump_optimizer import const
    from heatpump_optimizer.inputs import max_age_for, state_power_kw

    key, config = const.CONF_POWER_ENTITY, config_of(doc)
    rows = doc["states"].get(config.get(key), ())
    limit = max_age_for(key, config.get(const.CONF_STALENESS_SCALE) or 1.0,
                        on_change=not any(row[3] for row in rows))
    out: list[tuple[datetime, float | None]] = []
    for (at, state), row, later in zip(_states(doc, config.get(key)), rows, [*rows[1:], None]):
        out.append((at, state_power_kw(state)))
        if limit is not None:
            ends = datetime.fromisoformat(row[3] or row[0]) + timedelta(minutes=limit)
            if later is None or ends < datetime.fromisoformat(later[0]):
                out.append((ends, None))
    return out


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


#: The share of the energy whose price may be missing before its cost is unknown.
UNPRICED_SHARE = 0.01


def _bought(doc: dict, bounds: list[datetime]) -> list[tuple[datetime, float | None, float | None, float]]:
    """``(from, kWh, price, grid fee paid)`` of each stretch between the first bound and the
    last in which nothing changes and no bound falls; the kWh ``None`` where the meter read nothing."""
    from heatpump_optimizer.grid_fee import GridFeeSchedule

    power, price, config = power_kw(doc), price_per_kwh(doc), config_of(doc)
    fees, zone = GridFeeSchedule.from_config(config), ZoneInfo(doc.get("time_zone") or "UTC")
    fee_rows = [(at, _number(state.state)) for at, state in _states(doc, config.get("grid_fee_entity"))]
    marks = sorted({at for at, _v in power + price + fee_rows if bounds[0] < at < bounds[-1]} | set(bounds))
    out = []
    for begin, stop in zip(marks, marks[1:]):
        kw, fee = _in_force(power, begin), None
        kwh = None if kw is None else kw * (stop - begin).total_seconds() / 3600.0
        if kwh:
            fee = fees.interval_fee(begin.astimezone(zone), stop, _in_force(fee_rows, begin))
        out.append((begin, kwh, _in_force(price, begin), (kwh or 0.0) * (fee or 0.0)))
    return out


def metered(doc: dict, start: datetime, end: datetime) -> tuple[float | None, float | None]:
    """``(kWh, money)`` the recorded meter and price give over ``[start, end)``, the grid
    fee in the money; either is ``None`` where it was not recorded, never zero. Time
    the meter read nothing counts as neither. Energy bought while the price read nothing
    (a restart) costs what the rest did, up to ``UNPRICED_SHARE`` of it; past that the
    cost is not known."""
    if not any(kw is not None for _at, kw in power_kw(doc)):
        return None, None
    read = [(kwh, paid, fee) for _at, kwh, paid, fee in _bought(doc, [start, end]) if kwh is not None]
    energy = sum(kwh for kwh, _paid, _fee in read)
    known = [(kwh, paid) for kwh, paid, _fee in read if paid is not None]
    priced = sum(kwh for kwh, _paid in known)
    if not known or priced < (1.0 - UNPRICED_SHARE) * energy:
        return energy, None
    spot = sum(kwh * paid for kwh, paid in known)
    return energy, sum(fee for *_read, fee in read) + (spot * energy / priced if priced else 0.0)


def metered_spans(doc: dict, bounds: list[datetime]) -> list[tuple[float | None, float | None]]:
    """``(kWh, money)`` between each two neighbours of ``bounds``, for a comparison that must
    not count a span it only half knows: both ``None`` where the meter read nothing for any
    part of it, the money also where some of its energy has no price."""
    spans: list[list] = [[] for _ in bounds[1:]]
    for begin, *stretch in _bought(doc, bounds) if spans else ():
        spans[bisect_right(bounds, begin) - 1].append(stretch)
    return [(None, None) if any(kwh is None for kwh, _paid, _fee in span) else (
        sum(kwh for kwh, _paid, _fee in span),
        None if any(kwh and paid is None for kwh, paid, _fee in span)
        else sum(kwh * (paid or 0.0) + fee for kwh, paid, fee in span)) for span in spans]


def _number(raw: object) -> float | None:
    from heatpump_optimizer.const import finite_float

    return finite_float(raw)


def _in_force(series: list[tuple[datetime, float | None]], at: datetime) -> float | None:
    before = bisect_right(series, at, key=itemgetter(0))
    return series[before - 1][1] if before else None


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


def _check_home() -> dict:
    """A download as Home Assistant writes it: real ids outside the replay half, a meter
    in watts, a price in öre with VAT, a night fee, a room list holding a person."""
    day = "2026-01-15T0{}:00:00+01:00"
    config = {"indoor_temp_entity": "sensor.hall", "heat_pump_power_entity": "sensor.meter",
              "price_source": "entity", "price_entity": "sensor.spot", "price_vat": 1.25,
              "grid_fee_mode": "rules", "grid_fee_rules": "02:00-04:00 = 0.5",
              "room_temperature_entities": ["sensor.attic", "**REDACTED**", "sensor.cellar"]}
    masked = {**config, "indoor_temp_entity": "sensor.indoor_temp", "heat_pump_power_entity": "sensor.power",
              "price_entity": "sensor.price", "room_temperature_entities": ["sensor.r_n1", "sensor.r_n2"]}
    prices = [{"start": day.format(h), "end": day.format(h + 1), "value": v} for h, v in enumerate((80, 160, 40, 80))]
    learned = {"heat_loss_zone_entities": {"indoor_temp_entity": "sensor.hall", "outdoor_temp_entity": ""},
               "rooms": {"sensor.cellar": 1.0}, "past": [{"indoor_temp_entity": "sensor.hall"}]}
    bundle = {"schema": "hpo-debug/3", "stores": {"heatpump_optimizer_x_thermal_learning": learned}, "replay": {
        "time_zone": "Europe/Stockholm", "entry": {"data": masked, "options": {}}, "states": {
            "sensor.power": [[day.format(0), "2000", {"unit_of_measurement": "W"}, None],
                             [day.format(1), "unavailable", None, None], [day.format(2), "1000", None, None]],
            "sensor.price": [[day.format(0), "80", {"unit_of_measurement": "öre/kWh", "raw_today": prices}, None]]}}}
    return {"home_assistant": {}, "data": {"config": config, "debug": bundle}}


def gate_checks() -> list[tuple[str, bool, str]]:
    """The reader's own checks, run with ``debug_ingest.gate_checks``."""
    import copy
    import tempfile

    from heatpump_optimizer import const, fabric_learning, issued_forecasts

    wrapped = _check_home()
    bundle, bare = unwrap_download(wrapped), wrapped["data"]["debug"]
    doc, start = bundle["replay"], datetime.fromisoformat("2026-01-15T00:00:00+01:00")
    stores, restarted = seed_documents(bundle)
    held = stores["heatpump_optimizer_x_thermal_learning"]
    _, unnamed = seed_documents(bare)
    now = fabric_learning.learner_entities(config_of(doc))
    swapped = [bool(set(fabric_learning.swapped_learners(one["heat_loss_zone_entities"], now)))
               for one in (held, bare["stores"]["heatpump_optimizer_x_thermal_learning"])]

    def figures(hours: int = 4, prices: int = 4, fee: str = "", **change) -> tuple[float | None, float | None]:
        other = copy.deepcopy(doc)
        other["entry"]["data"].update(change)
        other["price_series_entity"] = "sensor.price"
        other["states"]["sensor.fee"] = [[start.isoformat(), fee, None, None]]
        spot = other["states"]["sensor.price"][0][2]
        spot["raw_today"] = spot["raw_today"][:prices]
        kwh, money = metered(other, start, start + timedelta(hours=hours))
        return kwh, None if money is None else round(money, 6)

    def gap(minutes: float) -> tuple[float | None, float | None]:
        """2 kW for two hours at one price, its sensor unavailable for ``minutes`` of them."""
        away = start + timedelta(minutes=30)
        kwh, money = metered({"entry": {"data": {"heat_pump_power_entity": "sensor.power"}},
                              "price_series_entity": "sensor.price", "states": {
            "sensor.power": [[start.isoformat(), "2", {"unit_of_measurement": "kW"}, None]],
            "sensor.price": [[start.isoformat(), "1", {"unit_of_measurement": "SEK/kWh"}, None],
                             [away.isoformat(), "unavailable", None, None],
                             [(away + timedelta(minutes=minutes)).isoformat(), "1", None, None]]}},
            start, start + timedelta(hours=2))
        return kwh, None if money is None else round(money, 6)

    def silent(polled: bool) -> tuple[tuple, list]:
        """2 kW reported each minute for an hour, no row for two, then 1 kW for one: whole, and by the hour."""
        hours = [start + timedelta(hours=n) for n in range(5)]
        told = (start + timedelta(minutes=30)).isoformat() if polled else None
        one = {"entry": {"data": {"heat_pump_power_entity": "sensor.power"}},
               "price_series_entity": "sensor.price", "states": {
            "sensor.power": [[start.isoformat(), "2", {"unit_of_measurement": "kW"}, told],
                             [hours[3].isoformat(), "1", None, hours[4].isoformat() if polled else None]],
            "sensor.price": [[start.isoformat(), "1", {"unit_of_measurement": "SEK/kWh"}, None]]}}
        return metered(one, hours[0], hours[4]), metered_spans(one, hours)

    def issued(hour: int, minute: int, *prices: float | None, fee: float = 0.0) -> dict:
        count = [0.0] * len(prices)
        return issued_forecasts.encode_row(
            start.replace(hour=hour, minute=minute), 15, "tibber", {
                "prices": [p or 0.0 for p in prices], "price_known": [p is not None for p in prices],
                **({"grid_fee": [fee] * len(prices)} if fee else {}), **{key: count for key in (
                    "outdoor_temps", "wind_speeds", "precipitation", "solar_radiation", "humidity")}},
            price_sources=const.PRICE_SOURCES)

    told = issued_prices({"issued_forecasts": [issued(1, 7, 1.5, 2.5, None, fee=0.5), issued(0, 50, 9.0, 9.0, 3.0)]})
    with tempfile.TemporaryDirectory() as folder:
        packed = Path(folder, "download")
        packed.write_bytes(gzip.compress(json.dumps(wrapped).encode()))
        unpacked = load_bundle(packed)
    try:
        refusal = str(replay_half({"replay": {}}))
    except SystemExit as err:
        refusal = str(err)
    lacking = [missing_replay(one) for one in (
        bundle, {"manifest": {"replay": "no recorder is set up"}}, {"replay": {"entry": {"data": {}}, "states": {"a.b": []}}})]
    # 2 kWh at 0.80 x 1.25, an hour unread, then 1 kWh each at 0.40 and 0.80 x 1.25 under the night fee.
    return [
        ("home download: the wrapper's configuration is kept beside the bundle, and a bare bundle is itself",
         bundle[CONFIG_KEY] == wrapped["data"]["config"] and unwrap_download(bare) is bare
         and unpacked == bundle, str(sorted(bundle))),
        ("home download: a replay half that cannot be replayed is refused by name",
         refusal == "REFUSED: the replay half holds no configuration", refusal),
        ("home download: one id map, lists paired without what the wrapper redacted, renames the stores, "
         "and the product then keeps every learner it would have restarted",
         id_map(bundle) == {"sensor.hall": "sensor.indoor_temp", "sensor.meter": "sensor.power",
                            "sensor.spot": "sensor.price", "sensor.attic": "sensor.r_n1", "sensor.cellar": "sensor.r_n2"}
         and held["rooms"] == {"sensor.r_n2": 1.0} and held["past"] == [{"indoor_temp_entity": "sensor.indoor_temp"}]
         and seed_documents({"replay": doc}) == ({}, []) and restarted == [] and swapped == [False, True],
         f"{id_map(bundle)} {held} {restarted} {swapped}"),
        ("home download: a bare bundle has no map, and names the keys whose learner starts again",
         unnamed == ["indoor_temp_entity"]
         and list(_learner_ids([{"a": "sensor.x"}], frozenset("a"))) == [("a", "sensor.x")], str(unnamed)),
        ("home download: lists of two lengths name no pair",
         dict(_pairs(["sensor.a"], ["sensor.b", "sensor.c"])) == {}, ""),
        ("home download: the meter is read in its unit and the price in its, with VAT and the night fee; "
         "the hour the meter read nothing counts as none",
         figures() == (4.0, 4.5), str(figures())),
        ("home download: the price entity's last price ends with its own hour and energy after it has no "
         "known cost, a single price holds, and a fee entity's reading is added",
         (figures(hours=5), figures(prices=2), figures(prices=1), figures(fee="0.1", grid_fee_mode="entity",
                                                                          grid_fee_entity="sensor.fee"))
         == ((5.0, None), (4.0, None), (4.0, 5.0), (4.0, 3.9)),
         f"{figures(hours=5)} {figures(prices=2)} {figures(prices=1)}"),
        ("home download: a restart's moment without a price costs what the rest did; an hour without one "
         "leaves the cost unknown, never nought",
         [gap(0.6), gap(60)] == [(4.0, 4.0), (4.0, None)], f"{gap(0.6)} {gap(60)}"),
        ("home download: a polled meter's reading ends half an hour after its last report, so two hours with "
         "no row are not metered and their spans not judged; a meter that reports on change holds",
         silent(True) == ((3.0, 3.0), [(2.0, 2.0), (None, None), (None, None), (1.0, 1.0)])
         and silent(False) == ((7.0, 7.0), [(2.0, 2.0)] * 3 + [(1.0, 1.0)]), f"{silent(True)} {silent(False)}"),
        ("home download: a home that fetches its own prices is priced on the sensor the replay half names, "
         "one with no price recorded has no cost, and one with no meter has neither",
         figures(price_source="tibber", grid_fee_mode="none") == (4.0, 3.2)
         and metered({**doc, "entry": {"data": {"heat_pump_power_entity": "sensor.power"}}}, start,
                     start + timedelta(hours=4)) == (4.0, None)
         and figures(heat_pump_power_entity="") == (None, None),
         f"{figures(price_source='tibber', grid_fee_mode='none')} {figures(heat_pump_power_entity='')}"),
        ("home download: the issued prices are the newest solve's, without its fee, on the step it covered",
         told == [["2026-01-14T23:45:00+00:00", 9.0], ["2026-01-15T00:00:00+00:00", 1.0],
                  ["2026-01-15T00:15:00+00:00", 2.0]], str(told)),
        ("home download: a replay says what it runs without: an input with no row, a set-point whose step "
         "no row states, and what the download names itself",
         lacking_lines({"inputs": ["number.a", "number.b", "sensor.c", "sensor.d"], "withheld": {
             "settings": ["x"], "states": []}, "states": {"number.a": [["t", "1", {"min": 1, "max": 2}, None]], "sensor.d": [
                 ["t", "1", {}, None]], "number.b": [["t", "1", {"min": 1, "max": 2, "step": 1}, None]], "sensor.c": []}})
         == ["RESULT inputs_without_a_row=sensor.c unit=identifier", "NOT STATED number.a: step",
             'RESULT withheld={"settings": ["x"]}']
         and lacking_lines({"states": {}}) == ["RESULT inputs_without_a_row=none unit=identifier", "RESULT withheld={}"], ""),
        ("home download: a bundle with nothing to replay says what is missing",
         lacking == [None, "the bundle holds no replay half (its manifest says: no recorder is set up)",
                     "the replay half holds no recorded state"], str(lacking)),
    ]
