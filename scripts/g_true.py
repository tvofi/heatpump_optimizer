from plant import *
async def one(bad):
    h = await House().boot(); await h.go(5); await h.call("set_away", active=True, return_time=(h.now + 9 * H).isoformat()); await h.go(1)
    k = "heatpump_optimizer_h_boost"; raw = json.loads(storage._DISK[k]); d = raw.get("data", raw); d["wishes"]["away"]["house"]["until"] = bad; storage._DISK[k] = json.dumps(raw)
    await h.crash(5); from heatpump_optimizer import away as a; w = a.wish_of(h.c); await h.go(35); await h.go(600); return h.on("away"), repr(w), doc("boost").get("wishes")
for b in (True, 1, 1e300): print("RESULT G", b, run(one(b)))
