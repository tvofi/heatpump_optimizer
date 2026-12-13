"""Reviewer-built probe (rev-4273): the hybrid interval replay under D12 rows the PR's
matrix does not list: two zones on, a heat meter present, a house flow meter present.
Runs tests/features_model.py's definitions, then calls its _hb_interval helper."""
import sys, io, contextlib
sys.path.insert(0, "tests")
sys.argv = ["features_model.py"]
g = {"__name__": "__fm__", "__file__": "tests/features_model.py"}
src = open("tests/features_model.py").read()
buf = io.StringIO()
try:
    with contextlib.redirect_stdout(buf):
        exec(compile(src, "tests/features_model.py", "exec"), g)
except SystemExit:
    pass
hb = g["_hb_interval"]; c = g["_hb_c"]; hy = g["_hy"]
def run(label, tank, **cfg):
    try:
        r = hb(tank, **cfg)
    except Exception as e:  # noqa: BLE001
        r = f"RAISED {type(e).__name__}: {e}"
    print(f"CELL {label:45s} tank={tank:5.1f} -> (space_row, store_row, delivered) = {r}")
for tank in (15.0, 28.0, 70.0):
    run("single zone (PR's row)", tank)
    run("two zones on", tank, **{c.CONF_TWO_ZONE_MODE: "on"})
seen = []
_orig = hy.observe
def _cap(coord, **f):
    if "interval" in f: seen.append(f["interval"])
    return _orig(coord, **f)
hy.observe = _cap
for tank in (22.0, 28.0, 32.0, 36.0):
    for label, cfg in (("single", {}), ("two zones on", {c.CONF_TWO_ZONE_MODE: "on"})):
        seen.clear(); hb(tank, **cfg)
        print(f"KWH {label:14s} tank={tank:5.1f} (source_kwh, store_charge_kwh) = {seen[-1]}")
