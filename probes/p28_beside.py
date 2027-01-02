"""The download of p27_live.py replayed as tools/replay/debug_replay.py replays one (its replay
half, cut to the lived window, its issued prices), each cycle's publish beside the live one's.

    python3 p28_beside.py LIVE.json DOWNLOAD.json [restart|reload planted at ISO]
"""
import collections, json, os, re, sys, tempfile
from datetime import datetime
from pathlib import Path
import debug_ingest, debug_replay, home_download, replay
from heatpump_optimizer import coordinator as cm
from homeassistant.util import dt as dt_util
replay.SETTLE_S = 600.0
live = json.loads(Path(sys.argv[1]).read_text()); ts = datetime.fromisoformat
bundle = debug_ingest.load_bundle(Path(sys.argv[2])); half = home_download.replay_half(bundle)
doc = {**half, "issued_prices": home_download.issued_prices(bundle)}
doc = debug_replay.trim_replay(doc, ts(live["start"]), ts(live["end"]))
if len(sys.argv) > 4: doc["controls"] = {{"restart": "cold_restarts", "reload": "reloads"}[sys.argv[3]]: [sys.argv[4]]}
def flat(node, path, out):
    if isinstance(node, dict):
        for k, v in node.items(): flat(v, f"{path}.{k}", out)
    elif isinstance(node, (list, tuple)):
        for i, v in enumerate(node): flat(v, f"{path}[{i}]", out)
    elif isinstance(node, bool) or node is None or isinstance(node, str): out[path] = node
    elif isinstance(node, (int, float)): out[path] = round(float(node), 6)
    return out
seen, lists = {}, {}
real = cm.HeatPumpOptimizerCoordinator._async_update_data
async def tick(self):
    data = await real(self); seen[dt_util.utcnow().isoformat()] = flat(data, "", {})
    lists[dt_util.utcnow().isoformat()] = {ts(r["starts_at"]).timestamp(): r["total"] for r in self._prices or ()}; return data
cm.HeatPumpOptimizerCoordinator._async_update_data = tick
with tempfile.TemporaryDirectory() as tmp:
    path = Path(tmp) / "f.json"; path.write_text(json.dumps(doc))
    out = replay.run_fixture(path, int(os.environ.get("STEP", "30")), None)
SKIP = re.compile(r"(_ms\b|wall|cpu|elapsed|work_|version|next_optimization|_age|ages|last_run|cycle_cost)")
def differ(a, b):
    if isinstance(a, float) and isinstance(b, float): return abs(a - b) > max(1e-3, 1e-3 * max(abs(a), abs(b)))
    return a != b
print("RESULT offenders", {k: v for k, v in out["counts"].items() if v}, "issued prices", len(doc["issued_prices"] or ()), "window", doc["window"])
for name, lines in sorted((out.get("offenders") or out.get("results") or {}).items()):
    for line in lines[:6] if isinstance(lines, list) else (): print("RESULT named", name, str(line)[:200])
for at, a in sorted(live["published"].items()):
    b = seen.get(at)
    if b is None: print("RESULT", at[11:16], "no such cycle in the replay"); continue
    d = {k: (a.get(k), b.get(k)) for k in {*a, *b} if differ(a.get(k), b.get(k)) and not SKIP.search(k)}
    tops = collections.Counter(re.split(r"[.\[]", k)[1] for k in d)
    print("RESULT", at[11:16], "fields", len(a), "differ", len(d), dict(tops.most_common(12)))
    if os.environ.get("SHOW", "") in at[11:16] and os.environ.get("SHOW"):
        firsts = {}
        for k in sorted(d): firsts.setdefault(re.sub(r"\[\d+\]", "[]", k), (k, d[k]))
        for k, v in firsts.values(): print("      ", k, v)
if os.environ.get("TOLD"):  # the outdoor forecast each plan was made on, and what it came to
    for at, a in sorted(live["published"].items()):
        b = seen.get(at) or {}
        pairs = [(a[k], b[k]) for k in a if k.startswith(".horizon.outdoor[") and isinstance(a[k], float) and isinstance(b.get(k), float)]
        off = [abs(x - y) for x, y in pairs]
        print("RESULT told", at[11:16], "outdoor steps", len(pairs), "off by over 0.5", sum(o > 0.5 for o in off), "worst", round(max(off or [0]), 2), "last five in the replay", [y for _x, y in pairs[-5:]], "in the home", [x for x, _y in pairs[-5:]],
              "cost", a.get(".predicted_cost"), b.get(".predicted_cost"), "first dhw slot", a.get(".dhw_plan.slots[0].start"), b.get(".dhw_plan.slots[0].start"))
if live.get("prices"):  # the price list the home had at each cycle beside the one the replay fetched
    for at, a in sorted(live["prices"].items()):
        b = {str(k): v for k, v in (lists.get(at) or {}).items()}
        ahead = {k: v for k, v in a.items() if float(k) >= ts(at).timestamp() - 900}
        wrong = {k: (v, b.get(k)) for k, v in ahead.items() if b.get(k) is None or abs(b[k] - v) > 6e-4}
        print("RESULT prices", at[11:16], "ahead", len(ahead), "missing", sum(k not in b for k in ahead), "another price", sum(k in b for k in wrong), "extra", len(set(b) - set(a)),
              [(datetime.fromtimestamp(float(k), ts(at).tzinfo).strftime("%d %H:%M"), v) for k, v in sorted(wrong.items()) if k in b][:3])
extra = sorted(set(seen) - set(live["published"]))
print("RESULT cycles the live home never ran:", [e[11:16] for e in extra])
