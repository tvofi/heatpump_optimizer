"""Scene C: corners. Each prints what the person sees."""
from plant import *
async def dst(which):
    """Away and a boost across the change of the clocks, ends given as a wall time; restarts and a reload inside. Minutes off the true end."""
    t0 = datetime(2026, 10, 24, 20, 10, tzinfo=UTC) if which == "autumn" else datetime(2026, 3, 28, 20, 10, tzinfo=UTC)
    h = await House(t0=t0).boot(); await h.go(5)
    import homeassistant.util.dt as d; z = d.DEFAULT_TIME_ZONE
    out = {}
    for hour, fold in ((2, 0), (2, 1), (4, 0)):
        end = datetime(t0.year, t0.month, t0.day + 1, hour, 40, tzinfo=z, fold=fold); end = end.astimezone(UTC).astimezone(z)
        h = await House(t0=t0).boot(); await h.go(5)
        await h.call("set_away", active=True, return_time=end.isoformat()); await h.call("set_boost", channel="dhw", duration=300); bend = h.now + 300 * M
        await h.go(90); await h.crash(4); await h.go(60); await h.reload()
        seen = {}
        def see():
            for k in ("away", "boost_dhw"):
                if h.up and not h.on(k): seen.setdefault(k, h.now)
        await h.go(330, each=see)
        out[f"{hour}:40/{fold}"] = {k: round((seen[k] - e).total_seconds() / 60) if k in seen else None for k, e in (("away", end), ("boost_dhw", bend))}
    return out
async def second():
    """Two asks: a later end, an earlier end, no end over an end, an end over no end, off; then a restart each time."""
    out = []
    for first, then in ((3, 6), (6, 3), (3, None), (None, 3)):
        h = await House().boot(); await h.go(5); t = h.now
        for x in (first, then): await h.call("set_away", active=True, return_time=(t + x * H).isoformat() if x else None); await h.go(10)
        await h.crash(5); off = []
        await h.go(420, each=lambda: off.append(round((h.now - t).total_seconds() / 60)) if not h.on("away") and not off else None)
        out.append((first, then, off))
    return out
async def outage_boost():
    """Away ended in an outage: then a boost of hot water is pressed. What the pump does, and what the switch says."""
    h = await House(room=22.6, tank=42.0).boot(); await h.go(30); await h.call("set_away", active=True, return_time=(h.now + 90 * M).isoformat())
    await h.go(60); h.prices = False; await h.go(40); a = h.told()
    await h.call("set_boost", channel="dhw", duration=60); await h.go(5); sw = h.sw["boost_dhw"]
    return a, h.told(), sw.is_on, sw.extra_state_attributes, "stale", h.c._plan_is_stale()
async def outage_boost_null():
    """The same with no Away: the plan is fresh."""
    h = await House(room=22.6, tank=42.0).boot(); await h.go(90); h.prices = False; await h.go(40); a = h.told()
    await h.call("set_boost", channel="dhw", duration=60); await h.go(5); sw = h.sw["boost_dhw"]
    return a, h.told(), sw.is_on, sw.extra_state_attributes, "stale", h.c._plan_is_stale()
async def garbage():
    """A spoilt end on the disk: no wish, never an endless one."""
    out = {}
    for bad in ("x", "nan", 1e300, True, [], {}, -5, "2026-13-01"):
        h = await House().boot(); await h.go(5); await h.call("set_away", active=True, return_time=(h.now + 9 * H).isoformat()); await h.go(1)
        k = "heatpump_optimizer_h_boost"; raw = json.loads(storage._DISK[k]); d = raw.get("data", raw)
        d["wishes"]["away"]["house"]["until"] = bad; storage._DISK[k] = json.dumps(raw)
        await h.crash(5); await h.go(35); out[str(bad)] = h.on("away")
    return out
async def clock1970():
    """A computer with no clock of its own boots in 1970, then the time is set."""
    out = {}
    for kind, d in (("away", dict(active=True)), ("boost_space", dict(channel="space", duration=240))):
        h = await House().boot(); await h.go(35); end = h.now + 240 * M
        if kind == "away": d["return_time"] = end.isoformat()
        await h.call("set_away" if kind == "away" else "set_boost", **d); await h.go(5); true = h.now; snap0 = dict(storage._DISK)
        for name, wrong in (("1970", datetime(1970, 1, 1, 0, 1, tzinfo=UTC)), ("2 h slow", true - 2 * H)):
            h2 = await House(disk=dict(snap0), t0=wrong).boot(); await h2.go(3); a = h2.on(kind)
            h2.now = true + 5 * M; h2.touch(); await h2.go(35); out[kind, name] = (a, h2.on(kind), h2.errors[:1])
    return out
async def ended_then_time():
    """A return time set in the minutes after an Away ended, before its cycle has run; and one in the past, and the switch after it."""
    h = await House().boot(); await h.go(30); await h.call("set_away", active=True, return_time=(h.now + 10 * M).isoformat()); SIM.jobs.clear()
    h.now += 11 * M; h.touch(); a = h.on("away")
    await h.call("set_away", return_time=(h.now + 5 * H).isoformat()); await h.go(35); b = h.on("away")
    await h.call("set_away", active=False); await h.call("set_away", return_time=(h.now + 20 * M).isoformat()); await h.go(60)
    await h.sw["away"].async_turn_on(); await h.go(1); c = h.on("away"); await h.sw["away"].async_turn_on(); await h.go(1)
    return dict(still_on_after_end=a, on_after_new_time=b, first_press_after_old_time=c, second=h.on("away"))
async def off_boost():
    """A boost in Off over a restart and its whole time; a boost under Away; a block under Away: on, acting, over at its end."""
    h = await House().boot(); await h.go(30); await h.call("set_mode", mode="off"); n = h.n
    await h.call("set_boost", channel="space", duration=60); await h.go(20); await h.crash(5); await h.go(20); a = h.on("boost_space"), h.n - n
    await h.go(25); b = h.on("boost_space"); await h.call("set_mode", mode="auto"); await h.go(30)
    return a, b, h.c.data["current_action"].get("mode"), h.errors[:1]
async def refused():
    """The sign-in refused for good after a crash with the pump held off, and the switch's integration is gone: how often setup is tried."""
    h = await House(room=22.6).boot(); await h.go(60); off = h.told()["switch.hp".split(".")[1]]
    h.auth = False; tries = []; real = h.load
    async def load(): tries.append(round(SIM.mono / 60)); await real()
    h.load = load
    if len(sys.argv) > 2:
        pass
    boot = h.touch
    def gone(): boot(); h.hass.states._states.pop("switch.hp", None); h.hass.states.set("switch.hp", FakeState("unavailable", last_updated=h.now))
    await_crash = h.crash
    h.touch = gone if "gone" in sys.argv else boot
    SIM.mono = 0; await await_crash(5); await h.go(200)
    return off, h.told()["hp"], len(tries), tries[:8]
for n in sys.argv[1].split(","):
    f = globals()[n]
    for a in (("autumn",), ("spring",)) if n == "dst" else ((),): print("RESULT C", n, *a, "|", run(f(*a), 400), flush=True)
