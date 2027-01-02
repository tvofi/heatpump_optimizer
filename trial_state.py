"""An asked source that looks like a price sensor: raw answers kept by Oslo day, pull_prices and the feed as built.

Run: HASTUB_TZ=Europe/Stockholm python trial_state.py <checkout of the feed branch> <home-assistant/core at 2026.12.4, with tests>
Throwaway: nothing here is production code.
"""
import asyncio
import json
import sys
from datetime import datetime, timedelta
from pathlib import Path
from zoneinfo import ZoneInfo

TREE, CORE = Path(sys.argv[1]), Path(sys.argv[2])
sys.path[:0] = [str(TREE / "tests"), str(TREE / "tests" / "hastub")]
from harness import FakeState  # noqa: E402
from homeassistant.util import dt as dt_util  # noqa: E402
from heatpump_optimizer import price_feed as pf  # noqa: E402
from heatpump_optimizer.const import CONF_PRICE_ENTITY, CONF_PRICE_SOURCE, CONF_PRICE_SURCHARGE, CONF_PRICE_VAT  # noqa: E402

OSLO, HOME, STEP = ZoneInfo("Europe/Oslo"), dt_util.DEFAULT_TIME_ZONE, timedelta(minutes=15)
D1 = datetime(2025, 10, 1, tzinfo=HOME)
END, OUT = D1 + timedelta(days=2), D1.replace(hour=12, minute=57)
CFG = {CONF_PRICE_SOURCE: "entity", CONF_PRICE_ENTITY: "sensor.p", CONF_PRICE_VAT: 1.25, CONF_PRICE_SURCHARGE: 0.1}


def recorded(day):
    d = json.loads((CORE / f"tests/components/nordpool/fixtures/delivery_period_{day}.json").read_text())
    return [{"start": datetime.fromisoformat(e["deliveryStart"]).isoformat(), "end": datetime.fromisoformat(e["deliveryEnd"]).isoformat(),
             "price": e["entryPerArea"]["SE3"]} for e in d["multiAreaEntries"]]


DAYS = {D1.date(): recorded("today"), (D1 + timedelta(days=1)).date(): recorded("tomorrow")}


def sensor(today, tomorrow, unit):
    return FakeState("1", attributes={"raw_today": today, "raw_tomorrow": tomorrow, "unit_of_measurement": unit})


class Asked:
    """The action, asked once for each Oslo day and shown as a price sensor's attributes."""

    def __init__(self, down=None):
        self.days, self.calls, self.failed, self.down = {}, [], 0, down

    async def call(self, day, now):
        self.calls.append(f"{now:%H:%M} for the {day:%d}")
        if self.down and self.down[0] <= now < self.down[1]:
            raise TimeoutError
        return DAYS[day] if day <= D1.date() or now >= OUT else []

    async def state(self, now):
        oslo = now.astimezone(OSLO)
        today, tomorrow = oslo.date(), oslo.date() + timedelta(days=1)
        self.days = {d: r for d, r in self.days.items() if d >= today}
        for day in [today] + ([tomorrow] if (oslo.hour, oslo.minute) >= (12, 45) else []):
            if day in self.days:
                continue
            try:
                rows = await self.call(day, now)
            except TimeoutError:
                self.failed += 1
                continue
            if rows:
                self.days[day] = rows
        return sensor(self.days.get(today, []), self.days.get(tomorrow, []), "SEK/MWh")


def grid(now):
    at, out = now.replace(minute=now.minute // 15 * 15), []
    while at < END:
        out.append(at)
        at += STEP
    return out


async def one_day(source, vat_off_at=None):
    feed, now, first, least, price, bad = pf.PriceFeed(), D1.replace(minute=5), None, 999, {}, []
    while now < D1 + timedelta(days=1):
        dt_util.freeze(now)
        cfg = {**CFG, CONF_PRICE_VAT: 1.0} if vat_off_at and now >= vat_off_at else CFG
        verdict, got = await pf.pull_prices(None, cfg, await source.state(now), "SEK", owner=None)
        if not (verdict=="ok" and feed.take(got, now)):
            bad.append(f"{now:%H:%M} {verdict}")
        known = feed.known_for(grid(now))
        if first is None and len(known)==len(grid(now)):
            first = now
        least, price[f"{now:%H:%M}"] = min(least, len(known)), known[0] if known else None
        now += 2 * STEP
    return feed, first, least, price, bad


async def main():
    at = D1.replace(hour=14, minute=5)
    for label, down in (("service up", None), ("down 13:00 to 14:20", (D1.replace(hour=13), D1.replace(hour=14, minute=20))),
                        ("down 00:00 to 02:20", (D1, D1.replace(hour=2, minute=20)))):
        source = Asked(down)
        feed, first, least, _, bad = await one_day(source)
        print(f"{label:20s} calls {len(source.calls)}, failed {source.failed}, tomorrow in the plan at {first:%H:%M}, fewest quarters known {least}, cycles without prices {bad}")
    hacs = [[{"start": r["start"], "value": r["price"] / 1000} for r in d] for d in DAYS.values()]
    dt_util.freeze(at)
    _, rows = await pf.pull_prices(None, CFG, sensor(*hacs, "SEK/kWh"), "SEK", owner=None)
    base, mine = pf.PriceFeed(rows).known_for(grid(at)), feed.known_for(grid(at))
    print("control, the HACS sensor with the same days:", len(base), "quarters, largest difference", max(abs(a - b) for a, b in zip(base, mine)))
    source = Asked()
    _, _, _, price, _ = await one_day(source, vat_off_at=D1.replace(hour=15))
    _, _, _, plain, _ = await one_day(Asked())
    print("VAT taken off at 15:00: price at 14:35", round(price["14:35"], 4), "was", round(plain["14:35"], 4), "| at 15:05", round(price["15:05"], 4), "was", round(plain["15:05"], 4), "| calls", len(source.calls))


asyncio.run(main())
