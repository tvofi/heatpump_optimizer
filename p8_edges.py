"""Chance changes of the running sensor (on, off, unavailable; from seconds to hours) and cycles at chance times:
the run seconds of every quarter against the signal's own confirmed edges."""
import heapq
from common import *


async def simulate(seed, minutes, days=3):
    rng = random.Random(seed)
    storage._DISK.clear()
    c = house(T0, minutes, compressor_freq_sensor="sensor.hz")
    c.hass.states.set("sensor.hz", FakeState("0", unit="Hz"))
    sig, heard = rs.signal_for(c), []
    await cycle(c, T0)
    rs.note(sig, T0)
    rs.subscribe(sig, heard.append)
    events, n = [], 0
    t, cls = T0 + timedelta(seconds=40), "0"
    while t < T0 + timedelta(days=days):
        cls = rng.choice([x for x in ("0", "45", "45", "unavailable") if x != cls])
        heapq.heappush(events, (t, 1, n, ("change", cls)))
        n += 1
        t += timedelta(seconds=rng.choice([5, 20, 29, 31, 45, 120, 600, 1500, 4000, 9000]) + rng.randrange(20))
    t = T0 + timedelta(minutes=minutes)
    while t < T0 + timedelta(days=days):
        heapq.heappush(events, (t, 2, n, ("cycle", None)))
        n += 1
        t += timedelta(minutes=minutes, seconds=rng.choice([0, 0, 1, 7, 40]))
    restarts = 0
    while events:
        at, _o, _n, (what, value) = heapq.heappop(events)
        sdt.freeze(at)
        if what == "change":
            c.hass.states.set("sensor.hz", FakeState(value, unit="Hz"))
            rs.note(sig, at)
            heapq.heappush(events, (at + timedelta(seconds=30), 0, n, ("timer", None)))
            n += 1
        elif what == "timer":
            rs.confirm(sig, at)
        elif what == "cycle":
            # the record's step comes up to 25 s after the writes; what changes meanwhile is heard first
            rs.refresh(sig, at)
            c.adopt_action({"mode": "eco", "power": 2.0, "dhw_power": 0.0, "space_reason": "cheap_price", "dhw_reason": "idle"})
            heapq.heappush(events, (at + timedelta(seconds=rng.choice([0, 1, 8, 25])), 3, n, ("step", None)))
            n += 1
        else:
            c._record_accuracy()
            await dr.async_note_cycle(c, at)
    return c, heard, restarts


def told(heard, first, count):
    """(seconds on, seconds of a known class) per quarter, by the confirmed edges."""
    on, known = [0.0] * count, [0.0] * count
    spans = [(a[0], b, a[1]) for a, b in zip(heard, [*(e[0] for e in heard[1:]), first + timedelta(minutes=15 * count)])]
    for a, b, cls in spans:
        if cls is None:
            continue
        x, end = max(0.0, (a - first).total_seconds()), (b - first).total_seconds()
        while x < end:
            i = int(x // 900)
            e = min(end, (i + 1) * 900.0)
            if i < count:
                known[i] += e - x
                on[i] += (e - x) * bool(cls)
            x = e
    return on, known


async def body():
    worst, off, total, empty, full = 0.0, 0, 0, 0, 0.0
    shown = []
    for minutes in (10, 30, 60, 120):
        bad = lost = 0
        for seed in range(12):
            c, heard, _ = await simulate(seed * 100 + minutes, minutes)
            first, n = T0 + timedelta(hours=3), 3 * 96 - 12 - 12
            on, known = told(heard, first, n)
            got = cells(dr.record_of(c), "on", first, n)
            for i in range(n):
                total += 1
                full += on[i]
                if got[i] is None:
                    if known[i] > 1:
                        bad += 1
                        lost += on[i]
                        shown.append((minutes, seed, i, None, round(on[i]), round(known[i])))
                elif abs(got[i] - on[i]) > 1.5:
                    bad += 1
                    lost += on[i] - got[i]
                    shown.append((minutes, seed, i, got[i], round(on[i]), round(known[i])))
        print(f"{minutes} min cycle, 12 seeds of 3 days: {bad} quarters differ from the signal's edges, {lost/3600:.2f} h of run time missing (negative: too much)", flush=True)
    print("quarters", total, "run hours", round(full / 3600, 1), "first ones (minutes, seed, quarter, cell, by the edges, known):", shown[:8])

run(body)
