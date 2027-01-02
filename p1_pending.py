"""Runs told by the real tracker (30 s debounce, its timer) against the seconds the record credits."""
import heapq
from common import *


async def simulate(minutes, days, edges, phase_s, step=0.0):
    storage._DISK.clear()
    c = house(T0, minutes, compressor_freq_sensor="sensor.hz")
    c.hass.states.set("sensor.hz", FakeState("0", unit="Hz"))
    sig = rs.signal_for(c)
    end = T0 + timedelta(days=days)
    events = [(t, 1, ("edge", on)) for t, on in edges]
    k = 0
    while (t := T0 + timedelta(seconds=phase_s, minutes=minutes * k)) <= end + timedelta(minutes=minutes):
        events.append((t, 2, ("cycle", None)))
        k += 1
    heapq.heapify(events)
    hits = 0
    while events:
        at, _o, (what, on) = heapq.heappop(events)
        sdt.freeze(at)
        if what == "edge":
            c.hass.states.set("sensor.hz", FakeState("45" if on else "0", unit="Hz"))
            rs.note(sig, at)
            heapq.heappush(events, (at + timedelta(seconds=30), 0, ("timer", at)))
        elif what == "timer":
            rs.confirm(sig, at)
        elif step and what.startswith("cycle"):
            # the record's own step comes ``step`` seconds after the write; an edge in between is heard first
            sdt.freeze(at)
            rs.refresh(sig, at)
            c.adopt_action({"mode": "optimizing", "power": 2.0, "dhw_power": 0.0, "space_reason": "cheap_price", "dhw_reason": "idle"})
            heapq.heappush(events, (at + timedelta(seconds=step), 3, ("tail", None)))
        elif what.startswith("cycle"):
            hits += rs.running_now(sig) is None
            await cycle(c, at)
        if what == "tail":
            hits += rs.running_now(sig) is None
            c._record_accuracy()
            await dr.async_note_cycle(c, at)
    return c, dr.record_of(c), hits


def truth(edges, start, count):
    out = [0.0] * count
    on_at = None
    for t, on in edges:
        if on:
            on_at = t
        elif on_at is not None:
            a, b = (on_at - start).total_seconds(), (t - start).total_seconds()
            on_at = None
            while a < b:
                q = int(a // 900)
                e = min(b, (q + 1) * 900.0)
                if 0 <= q < count:
                    out[q] += e - a
                a = e
    return out


def report(name, minutes, days, edges, phase_s, step=0.0):
    c, rec, hits = run(lambda: simulate(minutes, days, edges, phase_s, step))
    n = days * 96 - 8
    start = T0 + timedelta(hours=1)
    want, got = truth(edges, start, n), cells(rec, "on", start, n)
    missing = [i for i, v in enumerate(got) if v is None]
    wrong = [i for i, v in enumerate(got) if v is not None and abs(v - want[i]) > 2]
    lost = sum(want[i] for i in missing) + sum(want[i] - got[i] for i in wrong)
    print(f"{name}: {minutes} min cycle, {days} d, {len(edges)} starts and stops, {hits} cycles met a change under debounce; of {n} quarters "
          f"{len(missing)} have no run cell, {len(wrong)} a wrong one; run time {sum(want)/3600:.1f} h, missing from the record {lost/3600:.2f} h", flush=True)
    return missing, wrong


rng = random.Random(5)


def runs(days, per_day, avoid=None):
    out, t, gap = [], T0 + timedelta(minutes=7), 86400 / per_day
    while t < T0 + timedelta(days=days):
        on, off = t, t + timedelta(seconds=rng.uniform(0.3, 0.6) * gap)
        for e, v in ((on, True), (off, False)):
            if avoid:
                minutes, phase = avoid
                if ((e - T0).total_seconds() - phase) % (minutes * 60) > minutes * 60 - 40:
                    e -= timedelta(seconds=60)
            out.append((e.replace(microsecond=0), v))
        t += timedelta(seconds=gap)
    return sorted(out)


if __name__ == "__main__":
    for minutes in (10, 30, 60, 120):
        report("null control, no change near a cycle", minutes, 14, runs(14, 10, (minutes, 17)), 17)
        report("10 runs a day at any time", minutes, 14, runs(14, 10), 17)
    for minutes in (30, 120):
        cyc = [T0 + timedelta(seconds=17, minutes=minutes * k) for k in range(14 * 1440 // minutes)]
        e = [(t + timedelta(seconds=1), i % 2 == 0) for i, t in enumerate(cyc[2:])]
        report("each cycle switches the pump, which answers in 1 s; the record's step 2 s after the write", minutes, 14, e, 17, 2.0)
        e = [(t + timedelta(seconds=3), i % 2 == 0) for i, t in enumerate(cyc[2:])]
        report("null control of it: the pump answers after the record's step", minutes, 14, e, 17, 2.0)
