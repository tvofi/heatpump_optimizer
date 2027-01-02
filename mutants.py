"""Mutants of the start-up hand-back: each in its own copy of the tree, two at a time; prints the checks that turn red."""
import pathlib
import shutil
import subprocess
import sys
from concurrent.futures import ThreadPoolExecutor

SRC, W = pathlib.Path(sys.argv.pop(1)), pathlib.Path(sys.argv.pop(1))
C, O, P, I = "coordinator.py", "off_restore.py", "pump_arbiter.py", "__init__.py"
M = {
    "none": None,
    "base product": "base",
    "never planned never stale": (C, 'getattr(coord, "_last_optimization", 0) is None and (', "False and ("),
    "no arbiter pass": (C, "        if await _async_hand_back(coord):  # no cycle", "        if await _async_hand_back(coord) and False:  # no cycle"),
    "arbiter pass from the start": (C, "        if await _async_hand_back(coord):  # no cycle", "        if await _async_hand_back(coord) or True:  # no cycle"),
    "no begin before the first read": (I, "    await coordinator_module.async_begin(coordinator)\n", ""),
    "no tick at the start": (O, "    ended.append(async_track_time_interval(hass, _tick, _START_TICK))\n", ""),
    "no hand-back at each try": (O, "  # a failed setup runs these too\n    await hand_back()\n", "\n"),
    "failed try keeps its tick": (O, "    entry.async_on_unload(_end)  # a failed setup runs these too\n", ""),
    "start tick goes on behind a cycle": (O, "        if cycled():\n", "        if False:\n"),
    "each try restarts the count": (O, "time.monotonic() if held.begun is None else held.begun", "time.monotonic()"),
    "unload keeps the count": (O, "    held.begun = None\n", ""),
    "mode change keeps the count": (O, "    if new in SOLVING_MODES and old not in SOLVING_MODES:", "    if False:"),
    "tick armed with nothing owed": (O, "    if not (await _async_open(hass, entry, config)).armed:\n        return\n", "    await _async_open(hass, entry, config)\n"),
    "wall clock": (O, "import time\n", "from types import SimpleNamespace as _S\nfrom homeassistant.util import dt as _dt\n_wall = _S(monotonic=lambda: _dt.utcnow().timestamp())\n"),
}


def one(item):
    i, (name, m) = item
    d = W / f"m{i}"
    shutil.rmtree(d, ignore_errors=True)
    d.mkdir()
    for n in ("custom_components", "tests"):
        subprocess.run(["cp", "-r", str(SRC / n), str(d / n)], check=True)
    for n in SRC.iterdir():
        if n.name not in ("custom_components", "tests", ".git"):
            (d / n.name).symlink_to(n)
    if m == "base":
        for n in (I, C, O):
            q = "custom_components/heatpump_optimizer/" + n
            (d / q).write_text(subprocess.run(["git", "show", "0729969f69a3:" + q], cwd=SRC, capture_output=True, text=True, check=True).stdout)
    elif m:
        f = d / "custom_components/heatpump_optimizer" / m[0]
        t = f.read_text()
        assert t.count(m[1]) == 1, (name, t.count(m[1]))
        t = t.replace(m[1], m[2])
        if name == "wall clock":
            t = t.replace("time.monotonic()", "_wall.monotonic()")
        f.write_text(t)
    env = {"PYTHONPATH": f"{d}/tests:{d}/tests/hastub", "PATH": "/usr/bin:/bin"}
    r = subprocess.run([sys.executable, "-u", str(W / "quick.py")], cwd=d, env=env, capture_output=True, text=True, timeout=1500)
    red = [x.strip()[:150] for x in r.stdout.splitlines() if x.lstrip().startswith(("FAIL", "ERR"))]
    ok = sum(x.lstrip().startswith("ok ") for x in r.stdout.splitlines())
    shutil.rmtree(d, ignore_errors=True)
    print(f"{name}: {ok} ok, {len(red)} red {red}", flush=True)


with ThreadPoolExecutor(2) as ex:
    list(ex.map(one, [(i, kv) for i, kv in enumerate(M.items()) if len(sys.argv) < 2 or kv[0] in sys.argv[1:]]))
print("MUT-DONE")
