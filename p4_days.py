"""Every quarter against what really happened: days of 23 and 25 hours, restarts, gaps, a clock that is set.

HASTUB_TZ names the home's zone. A house with a power meter (1.9 kW), runs of seven minutes, one reason a cycle.
"""
import os
from collections import defaultdict
from zoneinfo import ZoneInfo
from common import *

ZONE = ZoneInfo(os.environ.get("HASTUB_TZ", "UTC"))
DISK = "heatpump_optimizer_lv_day_record"


def local(*a):
    return datetime(*a, tzinfo=ZONE).astimezone(timezone.utc)


def new_house(at, minutes):
    return house(at, minutes, heat_pump_power_entity="sensor.p", compressor_freq_sensor="sensor.hz")


async def drive(legs, minutes, longest=3 * 3600.0):
    """``legs``: (cycle instants, how the process before it ended: 'saved', 'killed' or None for the same one)."""
    storage._DISK.clear()
    c, energy, ran, acts, k = None, defaultdict(float), defaultdict(float), defaultdict(lambda: defaultdict(float)), 0
    lost = set()

    def spread(a, b, into, w):
        a, b = a.timestamp(), b.timestamp()
        while a < b:
            e = min(b, (a // 900 + 1) * 900.0)
            into(int(a // 900), (e - a) * w)
            a = e

    for cycles, ended in legs:
        if ended or c is None:
            if c is not None:
                if ended == "saved":
                    sdt.freeze(last + timedelta(seconds=90))
                    await dr.async_flush(c)
                    spread(last, last + timedelta(seconds=90), lambda q, s: acts[q].__setitem__(reason, acts[q][reason] + s), 1)
                rs.detach(rs.signal_for(c))
            c, last = new_house(cycles[0], minutes), None
        for at in cycles:
            new = f"r{k % 5}"
            k += 1
            if last is not None and 0 < (at - last).total_seconds() <= longest:
                spread(last, at, lambda q, s: acts[q].__setitem__(reason, acts[q][reason] + s), 1)
                if 180 <= (at - last).total_seconds() <= max(0.5, 1.25 * minutes / 60) * 3600 + 1:
                    spread(last, at, lambda q, s: energy.__setitem__(q, energy[q] + s), 1.9 / 3600)
            await cycle(c, at, new)
            sig = rs.signal_for(c)
            if at is not cycles[-1]:  # the process may end before the run would
                for m, on in ((1, True), (8, False)):
                    rs._publish(sig, (at + timedelta(minutes=m), on))
                spread(at + timedelta(minutes=1), at + timedelta(minutes=8), lambda q, s: ran.__setitem__(q, ran[q] + s), 1)
            last, reason = at, new
    return c, energy, ran, acts


def compare(name, c, energy, ran, acts, first, last, ends=()):
    """Quarters of [first, last): cells that say another thing than what happened, and cells empty where all is known."""
    rec = dr.record_of(c)
    a, n = int(first.timestamp()) // 900, int((last - first).total_seconds()) // 900
    got = {name: cells(rec, name, first, n) for name in ("space", "dhw", "on", "price", "why_space", "cost")}
    bad = defaultdict(list)
    for i in range(n):
        q = a + i
        e = None if got["space"][i] is None else got["space"][i] + got["dhw"][i]
        if (e or 0) > 0 and abs(e - energy[q]) > 0.002:
            bad["energy wrong"].append(i)
        if e is None and energy[q] > 0.4749:
            bad["energy missing"].append(i)
        if e and energy[q] == 0:
            bad["energy where none was settled"].append(i)
        if e and abs(got["price"][i] - 0.45 - price(datetime.fromtimestamp(q * 900, timezone.utc))) > 1e-4:
            bad["price wrong"].append(i)
        if e and abs(got["cost"][i] - energy[q] * got["price"][i]) > 0.005:
            bad["cost wrong"].append(i)
        if got["on"][i] is not None and abs(got["on"][i] - ran[q]) > 1.5:
            bad["run time wrong"].append((i, got["on"][i], round(ran[q])))
        if got["on"][i] is None and energy[q] > 0.4749 and ran[q]:
            bad["run time missing"].append(i)
        held = sorted(acts[q].values(), reverse=True)
        if got["why_space"][i] and held and (len(held) == 1 or held[0] - held[1] > 2) and acts[q].get(got["why_space"][i], 0) != held[0]:
            bad["reason wrong"].append((i, got["why_space"][i], dict(acts[q])))
    told = sum(v is not None for v in got["space"])
    print(f"{name}: {n} quarters, {told} with energy, {sum(v > 0.4749 for q, v in energy.items() if a <= q < a + n)} wholly settled; "
          + ("all right" if not bad else "; ".join(f"{k} {len(v)} {v[:3]}" for k, v in bad.items())), flush=True)


def every(start, end, minutes, phase=0):
    at, out = start + timedelta(seconds=phase), []
    while at <= end:
        out.append(at)
        at += timedelta(minutes=minutes)
    return out


async def body():
    for name, a, b, day in (("spring", local(2027, 3, 27), local(2027, 3, 29, 12), (2027, 3, 28)),
                            ("autumn", local(2026, 10, 24), local(2026, 10, 26, 12), (2026, 10, 25))):
        for minutes in (10, 30, 60, 120):
            for phase in (0, 433):
                c, *t = await drive([(every(a, b, minutes, phase), None)], minutes)
                first = local(*day)
                last = local(*day[:2], day[2] + 1)
                compare(f"{name} day, {minutes} min cycle, phase {phase} s", c, *t, first, last)
    a = local(2026, 11, 30, 0)
    midnight = local(2026, 12, 1)
    for ended in ("saved", "killed"):
        for minutes in (10, 30, 120):
            legs = [(every(a, midnight - timedelta(seconds=100), minutes, 200), None),
                    (every(midnight + timedelta(seconds=20), midnight + timedelta(hours=14), minutes), ended)]
            c, *t = await drive(legs, minutes)
            compare(f"restart at midnight of a new month, {ended}, {minutes} min", c, *t, a + timedelta(hours=1), midnight + timedelta(hours=13))
            legs = [(every(a + timedelta(hours=3 * k, minutes=7 if k else 0), a + timedelta(hours=3 * k + 3), minutes), ended if k else None) for k in range(12)]
            c, *t = await drive(legs, minutes)
            compare(f"restarts each third hour, {ended}, {minutes} min", c, *t, a + timedelta(hours=1), a + timedelta(hours=35))
    for ended in ("saved", "killed", None):
        for minutes in (10, 30, 120):
            legs = [(every(a, a + timedelta(hours=6, minutes=10), minutes), None), (every(a + timedelta(hours=18, minutes=20), a + timedelta(hours=40), minutes), ended)]
            c, *t = await drive(legs, minutes)
            compare(f"twelve hours missing, {ended or 'asleep in the same process'}, {minutes} min", c, *t, a, a + timedelta(hours=39))

run(body)
