"""Round 2: what the hand-back's own read of the alarm moves (notices, warnings, stores), odd alarms, let-go."""
import asyncio
import hashlib
import json
import re
import sys

from rig import FH, OR, QuarantiningStore, run  # noqa: F401
from s1 import show
from s2 import FAULT, st
from s3 import K
from heatpump_optimizer import issues

SEEN = []
_set, _clear, _save = issues.set_issue, issues.clear_issue, QuarantiningStore.async_save


def set_issue(h, i, r, **k):
    SEEN.append(("set", i, r, str(k.get("placeholders"))))
    return _set(h, i, r, **k)


def clear_issue(h, i, *a):
    SEEN.append(("clear", i))
    return _clear(h, i, *a)


async def save(self, data):
    SEEN.append(("save", str(getattr(self, "key", "?")), json.dumps(data() if callable(data) else data, sort_keys=True, default=str)))
    return await _save(self, data)


issues.set_issue, issues.clear_issue, QuarantiningStore.async_save = set_issue, clear_issue, save
FH._LOGGER.warning = lambda *a, **k: SEEN.append(("warn", a[0][:30]))
A = "binary_sensor.fault"


def acts(*rows):
    out = {}
    for m, v in rows:
        out.setdefault(m, []).append(st(A, v))
    return out


def h8(x):
    return hashlib.sha1(re.sub(r"rv_\d+", "E", json.dumps(x)).encode()).hexdigest()[:8]


def count(name, **k):
    SEEN.clear()
    if show(name, **k) is None:
        return
    saves = [s for s in SEEN if s[0] == "save"]
    rest = [s for s in SEEN if s[0] in ("set", "clear") and s[1] != "pump_fault_hold"]
    hold = [s[0] for s in SEEN if s[0] == "warn" or (s[0] != "save" and s[1] == "pump_fault_hold")]
    print(f"     saves={len(saves)}/{h8(saves)} notices={len(rest)}/{h8(rest)} hold={hold}", flush=True)


def letgo(way):
    async def after(c, hass, entry, go, put):
        from heatpump_optimizer import coordinator as C

        async def nothing(_c):
            return None
        tick = getattr(C, "_async_owed_back", nothing)  # the base has none
        n, real = [], hass.services.async_call

        async def call(dom, svc, data=None, **kw):
            n.append((svc, (data or {}).get("entity_id")))
            return await real(dom, svc, data, **kw)
        hass.services.async_call = call

        async def restore():
            await OR.async_unload(hass, entry, c.effective_config, final=way == "remove")
        for _ in range(3):  # ticks already under way when the let-go starts
            go(tick(c))
            await asyncio.sleep(0)
        t = go(OR.async_let_go(hass, entry, c.effective_config, "stop") if way == "stop" else c.async_shutdown(restore))
        for _ in range(40):
            go(tick(c))
            await asyncio.sleep(0)
        await asyncio.wait({t}, timeout=14)
        before = list(n)
        put("switch.hp", "off")  # a person, after the let-go
        for _ in range(20):
            go(tick(c))
            await asyncio.sleep(0)
        await asyncio.sleep(.05)
        return dict(done=t.done(), calls=before, after_letgo=n[len(before):], sw=hass.states.get("switch.hp").state,
                    task=c._refresh_task is not None, rel=c._entry_released)
    return after


def main():
    flick = [(m, "on" if m // 5 % 2 else "off") for m in range(80, 400, 5)]
    if sys.argv[1] == "count":
        for d in ("off", "control"):
            f = {"cfg": {**FAULT["cfg"], "pump_duty_mode": d}, "states": FAULT["states"]}
            count(f"{d} no alarm entity", duty=d)
            count(f"{d} no alarm entity, solves take 40", duty=d, solve_min=40)
            count(f"{d} no alarm entity, mode Off at 100", duty=d, actions={100: [lambda c, h, p: c.async_set_mode("off")]})
            count(f"{d} no alarm entity, hang 61", duty=d, hang="weather")
            count(f"{d} alarm quiet", **f)
            count(f"{d} alarm quiet, solves take 40", solve_min=40, **f)
            count(f"{d} alarm 80-200", actions=acts((80, "on"), (200, "off")), **f)
            count(f"{d} alarm 80-200, solves take 40", actions=acts((80, "on"), (200, "off")), solve_min=40, **f)
            count(f"{d} alarm each 5", actions=acts(*flick), **f)
            count(f"{d} alarm each 5, solves take 40", actions=acts(*flick), solve_min=40, **f)
            count(f"{d} alarm unavailable 80-", actions=acts((80, "unavailable")), **f)
            count(f"{d} alarm quiet, hang 61", hang="weather", **f)
            count(f"{d} alarm 80-300, hang 61", actions=acts((80, "on"), (300, "off")), hang="weather", **f)
            count(f"{d} alarm each 5, hang 61", actions=acts(*flick), hang="weather", **f)
    elif sys.argv[1] == "odd":
        for d, k in (("switch", K), ("all", FAULT)):
            for name, rows in (
                ("on 80, off 88, on 89", [(80, "on"), (88, "off"), (89, "on")]),
                ("on 80, off at 121 only", [(80, "on"), (121, "off"), (122, "on")]),
                ("on 80, off at 122 only", [(80, "on"), (122, "off"), (123, "on")]),
                ("on 80, unavailable 120-", [(80, "on"), (120, "unavailable")]),
                ("on 80, unknown 120, off 200", [(80, "on"), (120, "unknown"), (200, "off")]),
                ("unavailable 80-", [(80, "unavailable")]), ("unknown 80-", [(80, "unknown")]),
                ("on 116-", [(116, "on")]), ("on 116-125", [(116, "on"), (125, "off")]),
                ("on 80, unavailable 81-", [(80, "on"), (81, "unavailable")]),
                ("on 80, off 81", [(80, "on"), (81, "off")]),
                ("on 32, unavailable 63, off 300", [(32, "on"), (63, "unavailable"), (300, "off")]),
            ):
                show(f"{d}: {name}", hang="weather", actions=acts(*rows), **k)
    else:
        for hang, at in (("weather", 61), ("switch.hp", 31), ("number.valve", 61), ("mqtt", 61)):
            for hrs in (0.3, 0.97, 1.02, 3):
                for way in ("reload", "remove", "stop"):
                    r = show(f"{hang} {way} at {hrs}", hang=hang, at=at, hours=hrs, after=letgo(way))
                    print("     ", r and r["after"], flush=True)


if __name__ == "__main__":
    main()
