"""A switch whose attributes alone change: Home Assistant keeps last_changed, the replay's stand-in state moves it.

    python3 p31_attribute_rows.py OUT.json [minutes between attribute rows]   then   python3 p31_attribute_rows.py --compare A.json B.json

The committed synthetic-dhw-only.json with a pump switch, on from 02:10Z, in two arms: no further row, and a
row every ten minutes with the same value (a plug that reports its current as an attribute). The live home
reads the same last_changed in both."""
import json, re, sys, tempfile
from datetime import datetime, timedelta, timezone
from pathlib import Path
import replay
from heatpump_optimizer import coordinator as cm, runs
from homeassistant.util import dt as dt_util
replay.SETTLE_S = 600.0
src = json.loads(Path("tests/replay/synthetic-dhw-only.json").read_text())
START = datetime(2026, 1, 15, 3, tzinfo=timezone.utc); END = START + timedelta(hours=3)
src["window"] = {"start": START.isoformat(), "end": END.isoformat()}
src["entry"]["data"]["heat_pump_switch_entity"] = "switch.pump"; src["inputs"] = [*src["inputs"], "switch.pump"]
def flat(node, path, out):
    if isinstance(node, dict):
        for k, v in node.items(): flat(v, f"{path}.{k}", out)
    elif isinstance(node, (list, tuple)):
        for i, v in enumerate(node): flat(v, f"{path}[{i}]", out)
    elif isinstance(node, bool) or node is None or isinstance(node, str): out[path] = node
    elif isinstance(node, (int, float)): out[path] = round(float(node), 6)
    return out
real = cm.HeatPumpOptimizerCoordinator._async_update_data
real_age = runs.switch_age
def run(every):
    on = datetime(2026, 1, 15, 2, 10, tzinfo=timezone.utc); rows = [[on.isoformat(), "on", {"current": 0}, None]]
    at = on
    while every and at + timedelta(minutes=every) < END:
        at += timedelta(minutes=every); rows.append([at.isoformat(), "on", {"current": len(rows)}, None])
    doc = json.loads(json.dumps(src)); doc["states"]["switch.pump"] = rows
    seen, ages = {}, []
    async def tick(self):
        data = await real(self); seen[dt_util.utcnow().isoformat()[11:16]] = flat(data, "", {}); return data
    def age(switch, now):
        out = real_age(switch, now); ages.append((now.isoformat()[11:16], None if out is None else out.total_seconds() / 60)); return out
    cm.HeatPumpOptimizerCoordinator._async_update_data = tick; runs.switch_age = age
    with tempfile.TemporaryDirectory() as tmp:
        path = Path(tmp) / "f.json"; path.write_text(json.dumps(doc)); out = replay.run_fixture(path, 30, None)
    return seen, ages, {k: v for k, v in out["counts"].items() if v}
SKIP = re.compile(r"(_ms\b|wall|cpu|elapsed|work_|version|next_optimization|_age|ages|last_run|cycle_cost)")
if sys.argv[1] == "--compare":
    a, b = (json.loads(Path(f).read_text()) for f in sys.argv[2:4])
    print("RESULT offenders", a["offenders"], b["offenders"])
    for at in sorted(a["seen"]):
        x, y = a["seen"][at], b["seen"][at]
        d = {k: (x.get(k), y.get(k)) for k in {*x, *y} if x.get(k) != y.get(k) and not SKIP.search(k)}
        print("RESULT", at, "fields", len(x), "differ", len(d), sorted(d.items())[:6])
else:
    seen, _ages, offenders = run(int(sys.argv[2]) if len(sys.argv) > 2 else 0)
    Path(sys.argv[1]).write_text(json.dumps({"seen": seen, "offenders": offenders}))
    print("RESULT cycles", len(seen), offenders)
