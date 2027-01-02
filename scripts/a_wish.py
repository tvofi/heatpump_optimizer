"""Scene A: a wish against its end. For each: minutes late (+) or early (-) at which it went, by the switch the person sees."""
from plant import *
async def watch(h, name, end, minutes):
    """First minute the switch is off, against ``end``."""
    off = []
    def see():
        if h.up and not h.on(name) and not off: off.append(h.now)
    see(); await h.go(minutes, each=see)
    return "never off" if not off else round((off[0] - end).total_seconds() / 60)
ASK = {"boost_space": ("set_boost", dict(channel="space", duration=240)), "boost_dhw": ("set_boost", dict(channel="dhw", duration=240)),
       "block_space": ("set_boost", dict(channel="all", block=True, duration=240)), "away": ("set_away", dict(active=True))}
async def one(kind, fault, mode="auto"):
    h = await House().boot(); await h.go(33)
    if mode != "auto": await h.call("set_mode", mode=mode)
    svc, d = ASK[kind]; d = dict(d); end = h.now + 240 * M
    if kind == "away": d["return_time"] = end.isoformat()
    await h.call(svc, **d); first = h.on(kind); await h.go(40)
    if fault == "restart": await h.crash(7)
    if fault == "reload": await h.reload()
    if fault == "twice": await h.crash(7); await h.reload(); await h.crash(20)
    if fault == "noprice": h.prices = False
    if fault == "noprice+restart": await h.crash(7); h.prices = False
    if fault == "noprice+reload": h.prices = False; await h.go(30); await h.reload()
    if fault == "solver": F.solver = False
    if fault == "solver+restart": F.solver = False; await h.crash(7)
    if fault == "back": h.now -= 60 * M; h.touch(); await h.go(30)
    if fault == "back+restart": h.now -= 60 * M; h.touch(); await h.go(3); await h.crash(7)
    if fault == "forth": h.now += 60 * M; h.touch()
    if fault == "forth-back": h.now += 60 * M; h.touch(); await h.go(31); h.now -= 60 * M; h.touch()
    if fault == "second":  # a longer one over the first
        end = h.now + 300 * M
        await h.call(svc, **({**d, "duration": 300} if kind != "away" else {**d, "return_time": end.isoformat()}))
    if fault == "down-over": await h.crash(400)
    late = await watch(h, kind, end, 360)
    left = (doc("boost"), doc("away").get("active"))
    return first, late, h.errors[:1]
faults = ["none", "restart", "reload", "twice", "noprice", "noprice+restart", "noprice+reload", "solver", "solver+restart", "back", "back+restart", "forth", "forth-back", "second", "down-over"]
for kind in ASK:
    for f in faults:
        if len(sys.argv) > 1 and kind not in sys.argv[1:]: continue
        print("RESULT A", kind, "|", f, "|", run(one(kind, f)), flush=True)
