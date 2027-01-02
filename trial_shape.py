"""Answers of Home Assistant's Nord Pool action through the price feed being built.

Run: HASTUB_TZ=Europe/Stockholm python trial_shape.py <tree> <core at the newest release>
<tree>: a checkout of the feed branch. <core>: home-assistant/core, for its recorded Nord Pool days
(tests/components/nordpool/fixtures). Throwaway: nothing here is production code.
"""
import ast
import json
import sys
from datetime import datetime, timedelta
from pathlib import Path
from zoneinfo import ZoneInfo

TREE, CORE = Path(sys.argv[1]), Path(sys.argv[2])
sys.path[:0] = [str(TREE / "tests"), str(TREE / "tests" / "hastub")]
from harness import FakeHass, FakeState  # noqa: E402
from homeassistant.util import dt as dt_util  # noqa: E402
from heatpump_optimizer import config_flow as cf, price_feed as pf, price_model as pm  # noqa: E402
from heatpump_optimizer.const import CONF_PRICE_ENTITY, CONF_PRICE_SOURCE, CONF_PRICE_SURCHARGE, CONF_PRICE_VAT  # noqa: E402
from heatpump_optimizer.drift import utc_instant  # noqa: E402

OSLO, HOME, UTC = ZoneInfo("Europe/Oslo"), dt_util.DEFAULT_TIME_ZONE, ZoneInfo("UTC")
FIX = CORE / "tests/components/nordpool/fixtures"
Q = timedelta(minutes=15)


def answer(day, area="SE3"):
    """What services.get_prices answers for a recorded day: its own mapping."""
    d = json.loads((FIX / f"delivery_period_{day}.json").read_text())
    return {area: [{"start": datetime.fromisoformat(e["deliveryStart"]).isoformat(),
                    "end": datetime.fromisoformat(e["deliveryEnd"]).isoformat(),
                    "price": e["entryPerArea"][area]} for e in d["multiAreaEntries"]]}


TODAY, TOMORROW = answer("today"), answer("tomorrow")


def snapshot_rows():
    """The first recorded action answer of Home Assistant's own test, parsed, not run."""
    text = (CORE / "tests/components/nordpool/snapshots/test_services.ambr").read_text()
    body = text.split("# name: test_service_call[", 1)[1].split("\n", 1)[1].split("# ---", 1)[0]

    def lit(n):
        if isinstance(n, ast.Call):
            return lit(n.args[0])
        if isinstance(n, ast.Dict):
            return {lit(k): lit(v) for k, v in zip(n.keys, n.values)}
        if isinstance(n, ast.List):
            return [lit(v) for v in n.elts]
        return ast.literal_eval(n)
    return lit(ast.parse(body.strip(), mode="eval").body)


def steps(now, until):
    at = now.replace(minute=now.minute // 15 * 15, second=0, microsecond=0)
    out = []
    while at < until:
        out.append(at)
        at = (at.astimezone(UTC) + Q).astimezone(now.tzinfo)
    return out


print("[0] control: my copy of the action's mapping against the recorded answer")
snap = snapshot_rows()
print("recorded areas", list(snap), "rows", len(snap["SE3"]), "equal to mine:", snap["SE3"] == TODAY["SE3"])
print("first", TODAY["SE3"][0], "last end", TODAY["SE3"][-1]["end"], "| tomorrow rows", len(TOMORROW["SE3"]))

NOW = datetime(2025, 10, 1, 14, 5, tzinfo=HOME)
dt_util.freeze(NOW)
END = datetime(2025, 10, 3, 0, 0, tzinfo=HOME)


def local_rows(ans, price, start="start", end="end", iso=False):
    out = []
    for r in ans["SE3"]:
        s, e = (datetime.fromisoformat(r[k]).astimezone(HOME) for k in ("start", "end"))
        out.append({start: s.isoformat() if iso else s, end: e.isoformat() if iso else e, price: r["price"] / 1000})
    return out


def strip(rows, *drop):
    return [{k: v for k, v in r.items() if k not in drop} for r in rows]


def floats(ans):
    return [r["price"] / 1000 for r in ans["SE3"]]


def timed(ans):
    return [{"time": str(r["start"]), "price": r["price"]} for r in local_rows(ans, "price")]


UNIT = {"unit_of_measurement": "SEK/kWh"}
SHAPES = {
    "Nord Pool, HACS": {**UNIT, "currency": "SEK", "tomorrow_valid": True,
                        "today": floats(TODAY), "tomorrow": floats(TOMORROW),
                        "raw_today": local_rows(TODAY, "value"), "raw_tomorrow": local_rows(TOMORROW, "value")},
    "Nord Pool, Home Assistant": {**UNIT, "state_class": "measurement", "friendly_name": "Nord Pool SE3 Current price"},
    "ENTSO-E, HACS": {**UNIT, "prices_today": timed(TODAY), "prices_tomorrow": timed(TOMORROW), "prices": timed(TODAY) + timed(TOMORROW)},
    "Energi Data Service, HACS": {**UNIT, "today": floats(TODAY), "tomorrow": floats(TOMORROW), "tomorrow_valid": True,
                                  "raw_today": strip(local_rows(TODAY, "price", "hour"), "end"),
                                  "raw_tomorrow": strip(local_rows(TOMORROW, "price", "hour"), "end")},
    "Stromligning, HACS": {**UNIT, "prices": local_rows(TODAY, "price") + local_rows(TOMORROW, "price")},
    "EPEX Spot, HACS": {**UNIT, "data": local_rows(TODAY, "price_per_kwh", "start_time", "end_time", True)
                        + local_rows(TOMORROW, "price_per_kwh", "start_time", "end_time", True)},
    "Frank Energie, HACS": {**UNIT, "prices": local_rows(TODAY, "price", "from", "till") + local_rows(TOMORROW, "price", "from", "till")},
    "GE-Spot, HACS": {**UNIT, "today_interval_prices": strip(local_rows(TODAY, "value", "time"), "end"),
                      "tomorrow_interval_prices": strip(local_rows(TOMORROW, "value", "time"), "end")},
}
CFG = {CONF_PRICE_SOURCE: "entity", CONF_PRICE_ENTITY: "sensor.p", CONF_PRICE_VAT: 1.25, CONF_PRICE_SURCHARGE: 0.1}
GRID = steps(NOW, END)

print(f"\n[1] what setup and the cycle say to each shape, {len(GRID)} quarters from {NOW:%H:%M} to the end of tomorrow")
base = None
for name, attrs in SHAPES.items():
    hass = FakeHass({"sensor.p": FakeState("0.55", attributes=attrs)})
    form = cf.price_entity_error(hass, CFG, {})
    got = pm.prices_from_entity_state(hass.states.get("sensor.p"), 1.25, 0.1, "SEK", owner=hass)
    feed = pf.PriceFeed()
    ok = not isinstance(got, pm.PriceFailure) and feed.take(got, NOW)
    known = feed.known_for(GRID) if ok else []
    base = known if base is None else base
    print(f"{name:28s} form: {form or 'accepted':24s} cycle: {'rows ' + str(len(got)) if ok else got.kind:18s} quarters known {len(known)}")

print("\n[2] the same homes with the row rule's names as a table (trial only)")
LISTS = (("raw_today", "raw_tomorrow"), ("today", "tomorrow"), ("prices_today", "prices_tomorrow"),
         ("today_interval_prices", "tomorrow_interval_prices"), ("prices",), ("data",))
STARTS = ("start", "starts_at", "startsAt", "start_time", "time", "hour", "from", "timestamp")
VALUES = ("value", "total", "price", "price_per_kwh")


def table_rows(attrs, scale):
    for group in LISTS:  # the first group that reads, never all: some publish the same hours twice
        rows = [{"start": next((r[k] for k in STARTS if r.get(k)), None),
                 "value": next((r[k] for k in VALUES if r.get(k) is not None), None)}
                for key in group for r in (attrs.get(key) or ()) if isinstance(r, dict)]
        if out := pm.price_rows(rows, scale):
            return out
    return []


for name, attrs in SHAPES.items():
    rows = pm.apply_price_adjustments(table_rows(attrs, 1.0), 1.25, 0.1, "SEK")
    known = pm.known_prices_for(rows, GRID, dt_util.as_local)
    print(f"{name:28s} quarters known {len(known):3d}  equal to the HACS Nord Pool prices: {known == base}")

print("\n[3] the action's answer through the feed object")


def asked(ans_list, scale):
    rows = [r for a in ans_list for r in a["SE3"]]
    return pm.apply_price_adjustments(pm.price_rows(rows, scale), 1.25, 0.1, "SEK")


def median(rows):
    return sorted(r["total"] for r in rows)[len(rows) // 2] if rows else float("nan")


feed = pf.PriceFeed()
print("both days, per MWh told (0.001): taken", feed.take(asked([TODAY, TOMORROW], 0.001), NOW), end=" ")
k = feed.known_for(GRID)
print("quarters", len(k), "largest difference to the HACS sensor", max(abs(a - b) for a, b in zip(k, base)))
for cur, div in (("SEK", 1.0), ("EUR", 11.0)):
    raw = [{**r, "price": r["price"] / div} for a in (TODAY, TOMORROW) for r in a["SE3"]]
    rows = pm.price_rows(raw, 1.0)
    kept = pm.apply_price_adjustments(rows, 1.0, 0.0, cur)
    print(f"unit not told, {cur}: kept by the plausibility bound {len(kept)} of {len(rows)} "
          f"(bound {pm.price_bound(cur):g} per kWh), median {median(kept):.0f} {cur} per kWh")

print("\n[4] half an hour later tomorrow is not answered (service down), today is")
later = NOW + timedelta(minutes=30)
dt_util.freeze(later)
grid2 = steps(later, END)


def at(row):
    return utc_instant(datetime.fromisoformat(row["starts_at"]))


def take_kept(feed, rows, now):
    """The smallest change: what an answer does not reach stays held."""
    last = max(map(at, rows), default=None)
    tail = [r for r in feed.rows if last is not None and at(r) > last]
    return pf.PriceFeed.take(feed, rows + tail, now)


for label, take in (("take as built", pf.PriceFeed.take), ("take that keeps what the answer does not reach", take_kept)):
    feed = pf.PriceFeed(asked([TODAY, TOMORROW], 0.001))
    before = len(feed.known_for(grid2))
    ok = take(feed, asked([TODAY], 0.001), later)
    print(f"{label:48s} taken {ok}, quarters known {before} -> {len(feed.known_for(grid2))} of {len(grid2)}")
feed = pf.PriceFeed(asked([TODAY, TOMORROW], 0.001))
full = asked([TODAY, TOMORROW], 0.001)
take_kept(feed, full, later)
print("null control, a whole answer: rows equal to the built take:", feed.rows == full)
feed = pf.PriceFeed(pm.prices_from_entity_state(FakeState("1", attributes=SHAPES["Nord Pool, HACS"]), 1.25, 0.1, "SEK"))
half = {**SHAPES["Nord Pool, HACS"], "raw_tomorrow": [], "tomorrow": [], "tomorrow_valid": False}
b = len(feed.known_for(grid2))
feed.take(pm.prices_from_entity_state(FakeState("1", attributes=half), 1.25, 0.1, "SEK"), later)
print(f"the HACS sensor losing tomorrow for a while, as built: {b} -> {len(feed.known_for(grid2))}")

print("\n[5] which date is asked: the delivery day is Oslo's, not the home's")
by_day = {datetime(2025, 10, 1).date(): TODAY, datetime(2025, 10, 2).date(): TOMORROW}
for zone in ("Europe/Helsinki", "Europe/Stockholm"):
    now = datetime(2025, 10, 2, 0, 30, tzinfo=ZoneInfo(zone))
    for label, day in (("home's date", now.date()), ("Oslo's date", now.astimezone(OSLO).date())):
        feed = pf.PriceFeed()
        ok = feed.take(asked([by_day[day]], 0.001), now)
        print(f"{zone:17s} restart at 00:30, asks by the {label}: {day} -> price for now: {ok}")

print("\n[6] the answer dressed as the attributes the reader knows: no new reader, no new unit rule")
dt_util.freeze(NOW)


def dressed(today, tomorrow, unit, **more):
    return {"raw_today": today, "raw_tomorrow": tomorrow, "unit_of_measurement": unit, **more}


def read(attrs, cur="SEK"):
    got = pm.prices_from_entity_attributes(attrs, 1.25, 0.1, cur)
    return got if isinstance(got, pm.PriceFailure) else pm.known_prices_for(got, GRID, dt_util.as_local)


both = read(dressed(TODAY["SE3"], TOMORROW["SE3"], "SEK/MWh"))
print("both days:", len(both), "quarters, largest difference to the HACS sensor", max(abs(a - b) for a, b in zip(both, base)))
print("before tomorrow is out (empty list):", len(read(dressed(TODAY["SE3"], [], "SEK/MWh"))), "quarters known, no failure")
print("both lists empty:", repr(read(dressed([], [], "SEK/MWh"))))
OMIE = [[{**r, "price": r["price"] / 1000} for r in d["SE3"]] for d in (TODAY, TOMORROW)]
k = read(dressed(*OMIE, "SEK/kWh"))
print("OMIE shape (start, end, price per kWh):", len(k), "quarters, equal prices:", max(abs(a - b) for a, b in zip(k, base)) < 1e-9)
wrong = read(dressed(*OMIE, "SEK/MWh"))
print(f"OMIE read with Nord Pool's unit: first price {wrong[0]:.4f} instead of {base[0]:.4f}, no failure")
STAMPED = [[{"timestamp": r["start"], "price": r["price"]} for r in d] for d in OMIE]
print("EnergyZero and easyEnergy shape (timestamp, price per kWh):", repr(read(dressed(*STAMPED, "SEK/kWh"))))

print("\n[7] clock changes: the delivery day has 92 or 100 quarters")
for first, n in ((datetime(2027, 3, 28, tzinfo=OSLO), 92), (datetime(2026, 10, 25, tzinfo=OSLO), 100)):
    t0 = first.astimezone(UTC)
    rows = pm.price_rows([{"start": (t0 + i * Q).isoformat(), "price": float(i)} for i in range(n)])
    grid = [(t0 + i * Q).astimezone(HOME) for i in range(n)]
    got = pm.known_prices_for(rows, grid, dt_util.as_local)
    print(first.date(), n, "quarters, each step its own price:", got == [float(i) for i in range(n)],
          "| last step ends the delivery day:", (t0 + n * Q).astimezone(OSLO).strftime("%d %H:%M"))

print("\n[8] a series whose sensor names no unit, or one the grammar does not know")
CASES = (("SEK per kWh, no unit", 1.0, None, "SEK"), ("ore per kWh, no unit", 100.0, None, "SEK"),
         ("SEK per MWh, no unit", 1000.0, None, "SEK"), ("EUR per MWh, no unit", 1000.0 / 11, None, "EUR"),
         ("ore per kWh, says 'ore/kWh'", 100.0, "öre/kWh", "SEK"), ("ore per kWh, says only 'ore'", 100.0, "öre", "SEK"))
for label, factor, unit, cur in CASES:
    scaled = [{"start": r["start"], "value": r["value"] * factor} for r in SHAPES["Nord Pool, HACS"]["raw_today"]]
    attrs = {"raw_today": scaled, "raw_tomorrow": []} | ({"unit_of_measurement": unit} if unit else {})
    hass = FakeHass({"sensor.p": FakeState("1", attributes=attrs)})
    got = pm.prices_from_entity_attributes(attrs, 1.0, 0.0, cur)
    kept = [] if isinstance(got, pm.PriceFailure) else got
    print(f"{label:30s} form: {cf.price_entity_error(hass, CFG, {}) or 'accepted'}, rows kept {len(kept)} of {len(scaled)}, "
          f"median in the plan {median(kept):.2f} {cur}/kWh")
from heatpump_optimizer.inputs import normalize_price_per_kwh  # noqa: E402

USED = ("SEK/kWh", "EUR/kWh", "DKK/kWh", "Øre/kWh", "Öre/kWh", "øre/kWh", "ct/kWh", "€/kWh", "£/kWh", "p/kWh", "GBP/kWh",
        "EUR/MWh", "kr/kWh", "$/kWh", "CZK/kWh", "Kč/kWh", "PLN/kWh", "zł/kWh", "AUD/kWh", "c/kWh", "cents/kWh")
unread = [u for u in USED if normalize_price_per_kwh(1.0, u) is None]
print("unit texts the grammar reads:", len(USED) - len(unread), "of", len(USED), "| not read:", unread)

print("\n[9] what the cycle's own error rule tells the home when the action fails")
import importlib  # noqa: E402

import aiohttp  # noqa: E402
from homeassistant import exceptions as ha_exc  # noqa: E402

PKG = TREE / "custom_components" / "heatpump_optimizer"
mod = next(p.stem for p in sorted(PKG.glob("*.py")) if "def fetch_error(" in p.read_text())
fetch_error = importlib.import_module(f"heatpump_optimizer.{mod}").fetch_error
TEXT = json.loads((PKG / "strings.json").read_text())["issues"]
for err in (TimeoutError(), aiohttp.ClientConnectionError("refused"), ha_exc.HomeAssistantError("connection_error")):
    f = fetch_error(err, "x")
    key = f"price_feed_stale{f.price_suffix}"
    print(f"{type(err).__name__:22s} -> {key:28s} the text names Tibber: {'Tibber' in TEXT[key]['description']}")

print("\n[10] the smallest asked source, a whole day through the feed object as built (cycle 30 min, out at 12:57)")
import asyncio  # noqa: E402


class Action:
    """The action with the recorded days; ``down`` is a span in which every call times out."""

    def __init__(self, published, down):
        self.published, self.down, self.asked = published, down, []

    async def call(self, data):
        now = dt_util.now()
        self.asked.append(f"{now:%H:%M} for the {data['date'][-2:]}")
        if self.down and self.down[0] <= now < self.down[1]:
            raise TimeoutError
        day = datetime.fromisoformat(data["date"]).date()
        return {data["areas"]: by_day[day]["SE3"] if day == NOW.date() or now >= self.published else []}


async def ask(feed, action, now):
    """Ask for each Oslo day the held rows do not reach, tomorrow from 12:45; hand over held and new rows."""
    oslo = now.astimezone(OSLO)
    days = [oslo.date()] + ([oslo.date() + timedelta(days=1)] if (oslo.hour, oslo.minute) >= (12, 45) else [])
    for day in days:
        if feed.known_for([datetime(day.year, day.month, day.day, 23, 45, tzinfo=OSLO)]):
            continue
        rows = (await action.call({"config_entry": "id", "date": day.isoformat(), "areas": "SE3"}))["SE3"]
        if rows:
            got = pm.prices_from_entity_attributes({"raw_today": rows, "unit_of_measurement": "SEK/MWh"}, 1.25, 0.1, "SEK")
            feed.take(feed.rows + got, now)


async def one_day(down):
    feed, action, first, least, failed = pf.PriceFeed(), Action(NOW.replace(hour=12, minute=57), down), None, 999, 0
    now = NOW.replace(hour=0, minute=5)
    while now.date() == NOW.date():
        dt_util.freeze(now)
        try:
            await ask(feed, action, now)
        except TimeoutError:
            failed += 1
        known = len(feed.known_for(steps(now, END)))
        first = first or (now if known == len(steps(now, END)) else None)
        least = min(least, known)
        now += timedelta(minutes=30)
    return first, action.asked, failed, least, feed


for label, down in (("service up", None), ("service down 13:00 to 14:20", (NOW.replace(hour=13, minute=0), NOW.replace(hour=14, minute=20)))):
    first, calls, failed, least, feed = asyncio.run(one_day(down))
    print(f"{label:28s} calls {len(calls)}: {', '.join(calls)} | failed {failed} | tomorrow in the plan at {first:%H:%M} | fewest quarters known in any cycle {least}")
dt_util.freeze(NOW)
same = feed.known_for(GRID)
print("prices equal to the HACS sensor's:", max(abs(a - b) for a, b in zip(same, base)) < 1e-9, len(same), "quarters")
