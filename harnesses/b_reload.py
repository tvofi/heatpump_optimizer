"""D16 round 12, seat b: states `restart` and `upgrade` (VALUE) for the seat's writers.

Metric: after a `partial` cycle on release A writes the store, a fresh FakeHass (device states copied,
the stub store's documents carried over) and a fresh coordinator on THIS tree run `partial` again; the
count of service calls to number.freq / number.valve / number.offset / switch.vvc / switch.dis /
ECL110 topics whose value breaks partial's row (freq on the seeded law delivering 3 kW within one
decile, valve 20, displace 2, hot-water pump per its window, no disinfection write), plus each entity
whose final device state breaks it. A = this tree (`restart`) or the previous tag v10.4.21's package
(`upgrade`, exported by `git archive` under $TMPDIR and run in a child process).
Keyed on the values recorded by hass.services.calls and the device states the settle applies.
Command:  PYTHONPATH=tests/hastub python3 dev/audit/rounds/round12/D16/b_reload.py
Expected (unedited): RESULT bad_<writer>_<restart|upgrade>=0.
Perturbation: --perturb valve_plus1 (the valve write sends target+1) moves bad_valve_* to >=1.
Baseline: 20d2f3a9e583cf61f8e76cfa9ff6b0c024b9d674. Machine: Linux sandbox, CPython 3.
"""
from __future__ import annotations

import os

for _v in ("OMP_NUM_THREADS", "OPENBLAS_NUM_THREADS", "MKL_NUM_THREADS", "NUMEXPR_NUM_THREADS", "VECLIB_MAXIMUM_THREADS"):
    os.environ.setdefault(_v, "1")

import asyncio  # noqa: E402
import json  # noqa: E402
import logging  # noqa: E402
import subprocess  # noqa: E402
import sys  # noqa: E402
import tempfile  # noqa: E402
import time  # noqa: E402
from datetime import timedelta  # noqa: E402

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
import b_rig as R  # noqa: E402
from homeassistant.helpers import storage as _st  # noqa: E402

logging.disable(logging.CRITICAL)
PERTURB = sys.argv[sys.argv.index("--perturb") + 1] if "--perturb" in sys.argv else None
AT = R.T0 + timedelta(minutes=31)
F, P = 1.0, 5.0
PART = 3.0
ENT = ("number.freq", "number.valve", "number.offset", "switch.vvc", "switch.dis",
       "mqtt:ecl110/displace/set", "mqtt:ecl110/command")


def kw_at(hz):
    return 1.0 + (hz - 20.0) * 4.0 / 70.0


def seed(c):
    from heatpump_optimizer import freq_control
    for d in range(10):
        mid = 20.0 + (d + 0.5) * 7.0
        for _ in range(int(freq_control.FREQ_MIN_SAMPLES) + 1):
            c._freq_map.observe(mid, kw_at(mid), 20.0, 90.0)


def cfg(kind):
    return R.config(dhw_temp_entity="sensor.tank", heat_curve_target_kind=kind, heat_curve_persistent_band_k=3.0)


async def phase_a(kind, out):
    """Release A: partial written, then the store and device states dumped."""
    hass = R.make_hass(tank=45.0)
    entry = R.FakeEntry(data=cfg(kind), entry_id=f"reload_{kind}")
    c = R.coord(hass, entry)
    seed(c)
    c._mode = R.MODE_AUTO
    c._optimization_result = R.plan([PART] * 8, [0.0] * 8, [2.0] * 8, [20.0] * 8, [21.5] * 8)
    await R.cycle(c, AT)
    R.settle(hass)
    for fn in ("_async_save_thermal_learning",):
        if hasattr(c, fn):
            try:
                await getattr(c, fn)()
            except Exception:  # noqa: BLE001
                pass
    await asyncio.sleep(0)
    dump = {"disk": dict(_st._DISK), "versions": dict(_st._VERSIONS),
            "states": {e: hass.states.get(e).state for e in (*ENT, "number.dhw_set", "number.water_set", "select.pump_mode", "switch.hp")}}
    with open(out, "w") as fh:
        json.dump(dump, fh)


async def phase_b(kind, dump):
    _st._DISK.clear()
    _st._DISK.update(dump["disk"])
    _st._VERSIONS.clear()
    _st._VERSIONS.update(dump["versions"])
    base = dict(R.BASE)
    base.update({k: v for k, v in dump["states"].items() if k in base})
    hass = R.make_hass(base=base, tank=45.0)
    entry = R.FakeEntry(data=cfg(kind), entry_id=f"reload_{kind}")
    c = R.coord(hass, entry)
    seed(c)
    if PERTURB == "valve_plus1":
        import heatpump_optimizer.coordinator as cm
        real = cm._valve_write_problem

        async def plus1(h, e, t):
            return await real(h, e, t + 1.0)
        cm._valve_write_problem = plus1
    c._mode = R.MODE_AUTO
    c._optimization_result = R.plan([PART] * 8, [0.0] * 8, [2.0] * 8, [20.0] * 8, [21.5] * 8)
    await R.cycle(c, AT + timedelta(minutes=6))
    calls = R.settle(hass)
    from heatpump_optimizer import pump_schedule
    params = c._ctx._thermal_params
    vvc_on, _ = pump_schedule.vvc_should_run_at(AT, params if params.dhw_windows_active else None, c._ctx._config.vvc_lead_minutes, [])
    w = {e: [] for e in ENT}
    for _d, service, data in calls:
        k = R.key(data)
        if k not in w:
            continue
        if service == "publish":
            pl = str(data["payload"])
            w[k].append(float(json.loads(pl)["command"]["displace"]) if pl.startswith("{") else float(pl))
        elif service in ("turn_on", "turn_off"):
            w[k].append(service == "turn_on")
        else:
            w[k].append(float(data["value"]))
    st = {e: hass.states.get(e).state for e in ENT}
    need = 20.0 + (PART - 1.0) * 70.0 / 4.0
    bad = {
        "freq": sum(1 for h in w["number.freq"] if not (kw_at(h) >= PART - 1e-9 and h <= need + 7)) + int(kw_at(float(st["number.freq"])) < PART - 1e-9),
        "valve": sum(1 for v in w["number.valve"] if v != 20.0) + int(float(st["number.valve"]) != 20.0),
        "eclset": sum(1 for d in w["mqtt:ecl110/displace/set"] if d != 2.0) + int(float(st["mqtt:ecl110/displace/set"]) != 2.0),
        "eclcmd": sum(1 for d in w["mqtt:ecl110/command"] if d != 2.0) + int(float(st["mqtt:ecl110/command"]) != 2.0),
        ("persist" if kind == "persistent" else "offset"): sum(1 for o in w["number.offset"] if o != 2.0) + int(float(st["number.offset"]) != 2.0),
        "vvc": sum(1 for x in w["switch.vvc"] if x != vvc_on) + int((st["switch.vvc"] == "on") != vvc_on),
        "dis": len(w["switch.dis"]) + int(st["switch.dis"] != "off"),
    }
    return bad, w, st


async def main():
    if "--phase-a" in sys.argv:
        await phase_a(sys.argv[sys.argv.index("--phase-a") + 1], sys.argv[sys.argv.index("--out") + 1])
        return
    t0, c0 = time.process_time(), time.thread_time()
    tmp = tempfile.mkdtemp(prefix="b_reload_")
    old = os.path.join(tmp, "old")
    os.makedirs(old)
    arc = subprocess.run(["git", "archive", "v10.4.21", "custom_components", "tests"],
                         capture_output=True, check=True).stdout
    subprocess.run(["tar", "-x", "-C", old], input=arc, check=True)
    for label, root in (("restart", os.getcwd()), ("upgrade", old)):
        for kind in ("offset", "persistent"):
            out = os.path.join(tmp, f"{label}_{kind}.json")
            env = dict(os.environ, PYTHONPATH="tests/hastub")
            r = subprocess.run([sys.executable, os.path.abspath(__file__), "--phase-a", kind, "--out", out],
                               cwd=root, env=env, capture_output=True, text=True)
            if r.returncode:
                print(f"RESULT phase_a_failed_{label}_{kind}=1")
                print(r.stderr[-2000:])
                continue
            dump = json.load(open(out))
            bad, w, st = await phase_b(kind, dump)
            print(f"# {label}/{kind}: stored keys {len(dump['disk'])}; writes {w}; device {st}")
            for name, n in bad.items():
                if kind == "persistent" and name not in ("persist",):
                    continue
                print(f"RESULT bad_{name}_{label}{'' if kind == 'offset' else ''}={n}")
    pc, tc = time.process_time() - t0, time.thread_time() - c0
    print(f"RESULT thread_factor={pc / tc if tc else 1.0:.3f}  # child processes excluded from both")
    print(f"RESULT load1={os.getloadavg()[0]:.2f}")
    try:
        sw = [ln for ln in open("/proc/vmstat") if ln.startswith("pswpin")][0].split()[1]
    except Exception:  # noqa: BLE001
        sw = "na"
    print(f"RESULT swapins={sw}")


asyncio.run(main())
