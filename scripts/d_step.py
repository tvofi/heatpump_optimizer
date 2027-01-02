"""One leg of a walk between releases: d_step.py IN OUT MIN PRESS...  The disk, the pump and the room are carried; PRESS: away:H, away, home, boost:CH:MIN, block:MIN, mode:X, end:H, none."""
from plant import *
src, dst, mins, press = sys.argv[1], sys.argv[2], int(sys.argv[3]), sys.argv[4:]
async def leg():
    if src == "-": h = await House().boot(); await h.go(31)
    else:
        d = json.load(open(src)); h = House(disk=d["disk"], t0=datetime.fromisoformat(d["now"]) + 5 * M, room=d["room"], pump={k: tuple(v) for k, v in d["pump"].items()}); await h.boot()
        await h.go(1)
    for p in press:
        w, *a = p.split(":")
        if w == "away": await h.call("set_away", active=True, **({"return_time": (h.now + float(a[0]) * H).isoformat()} if a else {}))
        if w == "end": await h.call("set_away", return_time=(h.now + float(a[0]) * H).isoformat())
        if w == "home": await h.call("set_away", active=False)
        if w == "boost": await h.call("set_boost", channel=a[0], duration=float(a[1]))
        if w == "stop": await h.call("set_boost", channel=a[0], active=False)
        if w == "block": await h.call("set_boost", channel="all", block=True, duration=float(a[0]))
        if w == "mode": await h.call("set_mode", mode=a[0])
    await h.go(mins)
    def end(n):
        x = (h.sw[n].extra_state_attributes or {}).get("finishes_at") if h.on(n) else None; return x and x[5:16]
    see = dict(now=h.now.isoformat()[5:16], away=h.on("away"), ret=str(h.sw["away_return"].native_value)[5:16] if "away_return" in h.sw else [k for k in h.sw if "ret" in k],
               boost={c: end("boost_" + c) for c in ("dhw", "space") if h.on("boost_" + c)}, block={c: end("block_" + c) for c in ("dhw", "space") if h.on("block_" + c)},
               mode=h.c.mode, err=h.errors[:1])
    disk = {k: v for k, v in storage._DISK.items()}
    for cb in list(h.entry._on_unload):
        if asyncio.iscoroutine(g := cb()): g.close()
    json.dump(dict(disk=disk, now=h.now.isoformat(), room=h.room, pump=h.pump), open(dst, "w")); return see
print("RESULT D", os.path.basename(os.getcwd()), press, run(leg()), flush=True)
